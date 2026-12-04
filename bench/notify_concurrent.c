// SPDX-License-Identifier: GPL-2.0
// For workers > 1, usecs_per_op is amortized total time / total calls, not per-request latency.
// --svc-us N makes the listener busy-wait N us between RECV and SEND to model
// supervisor work. --gap-us N busy-waits N us after SEND, before the next RECV,
// to model work after the reply (skipped after the last reply).
// --work-us N makes each worker busy-wait N us between its syscalls to model
// application work (skipped after the worker's last syscall).
// --listener-cpu N pins only the listener (parent) after all
// workers are forked, so workers keep the inherited CPU mask.

// Preliminary seccomp user-notification benchmark with concurrent workers.
// One invocation performs one measurement and prints only metric,value lines.
#define _GNU_SOURCE
#include <errno.h>
#include <err.h>
#include <inttypes.h>
#include <limits.h>
#include <linux/filter.h>
#include <linux/seccomp.h>
#include <sched.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/prctl.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#ifndef SECCOMP_USER_NOTIF_FD_SYNC_WAKE_UP
#define SECCOMP_USER_NOTIF_FD_SYNC_WAKE_UP (1UL << 0)
#endif
#ifndef SECCOMP_IOCTL_NOTIF_SET_FLAGS
#define SECCOMP_IOCTL_NOTIF_SET_FLAGS SECCOMP_IOW(4, __u64)
#endif

static uint64_t parse_u64(const char *s, const char *name)
{
	char *end;
	unsigned long long n;

	errno = 0;
	n = strtoull(s, &end, 10);
	if (errno || end == s || *end || !n)
		errx(EXIT_FAILURE, "invalid %s: %s", name, s);
	return (uint64_t)n;
}

static uint64_t parse_us(const char *s, const char *name)
{
	char *end;
	unsigned long long n;

	errno = 0;
	n = strtoull(s, &end, 10);
	if (errno || end == s || *end || s[0] == '-' || n > 1000000)
		errx(EXIT_FAILURE, "invalid %s (0..1000000): %s", name, s);
	return (uint64_t)n;
}

static int parse_cpu(const char *s, const char *name)
{
	char *end;
	long cpu;

	errno = 0;
	cpu = strtol(s, &end, 10);
	if (errno || end == s || *end || cpu < 0 || cpu >= CPU_SETSIZE)
		errx(EXIT_FAILURE, "invalid %s CPU: %s", name, s);
	return (int)cpu;
}

static void pin_task(pid_t pid, int cpu, const char *name)
{
	cpu_set_t set;

	CPU_ZERO(&set);
	CPU_SET(cpu, &set);
	if (sched_setaffinity(pid, sizeof(set), &set))
		err(EXIT_FAILURE, "pin %s to CPU %d", name, cpu);
}

static uint64_t now_ns(void)
{
	struct timespec ts;

	if (clock_gettime(CLOCK_MONOTONIC, &ts))
		err(EXIT_FAILURE, "clock_gettime");
	return (uint64_t)ts.tv_sec * 1000000000ULL + (uint64_t)ts.tv_nsec;
}

static void busy_wait_us(uint64_t us)
{
	uint64_t end = now_ns() + us * 1000;

	while (now_ns() < end)
		;
}

static void write_byte(int fd)
{
	char c = 'x';
	ssize_t n;

	do {
		n = write(fd, &c, 1);
	} while (n < 0 && errno == EINTR);
	if (n != 1)
		err(EXIT_FAILURE, "write");
}

static void read_byte(int fd)
{
	char c;
	ssize_t n;

	do {
		n = read(fd, &c, 1);
	} while (n < 0 && errno == EINTR);
	if (n != 1)
		errx(EXIT_FAILURE, "read: expected one byte");
}

static int make_listener(void)
{
	struct sock_filter filter[] = {
		BPF_STMT(BPF_LD | BPF_W | BPF_ABS,
			 offsetof(struct seccomp_data, nr)),
		BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, __NR_gettid, 0, 1),
		BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_USER_NOTIF),
		BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ALLOW),
	};
	struct sock_fprog prog = {
		.len = sizeof(filter) / sizeof(filter[0]),
		.filter = filter,
	};
	int fd;

	if (prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0))
		err(EXIT_FAILURE, "PR_SET_NO_NEW_PRIVS");
	fd = syscall(__NR_seccomp, SECCOMP_SET_MODE_FILTER,
		     SECCOMP_FILTER_FLAG_NEW_LISTENER, &prog);
	if (fd < 0)
		err(EXIT_FAILURE, "install seccomp listener");
	return fd;
}

int main(int argc, char **argv)
{
	uint64_t loops = 100000, svc_us = 0, gap_us = 0, work_us = 0, total, i;
	unsigned workers = 4, w;
	int sync_mode = 0, worker_cpu = -1, listener_cpu = -1;
	int listener, start_pipe[2], ready_pipe[2];
	pid_t *children;
	struct timespec start, stop;
	double seconds;

	for (int a = 1; a < argc; a++) {
		if (!strcmp(argv[a], "-w") && a + 1 < argc) {
			uint64_t n = parse_u64(argv[++a], "workers");
			if (n > 64)
				errx(EXIT_FAILURE, "workers must be 1..64");
			workers = (unsigned)n;
		} else if (!strcmp(argv[a], "-l") && a + 1 < argc) {
			loops = parse_u64(argv[++a], "loops");
		} else if (!strcmp(argv[a], "--worker-cpu") &&
		           a + 1 < argc) {
			worker_cpu = parse_cpu(argv[++a], "worker");
		} else if (!strcmp(argv[a], "--listener-cpu") &&
		           a + 1 < argc) {
			listener_cpu = parse_cpu(argv[++a], "listener");
		} else if (!strcmp(argv[a], "--svc-us") && a + 1 < argc) {
			svc_us = parse_us(argv[++a], "svc-us");
		} else if (!strcmp(argv[a], "--gap-us") && a + 1 < argc) {
			gap_us = parse_us(argv[++a], "gap-us");
		} else if (!strcmp(argv[a], "--work-us") && a + 1 < argc) {
			work_us = parse_us(argv[++a], "work-us");
		} else if (!strcmp(argv[a], "--sync-mode")) {
			sync_mode = 1;
		} else {
			errx(EXIT_FAILURE,
			     "usage: %s [-w workers] [-l loops-per-worker] "
			     "[--worker-cpu N] [--listener-cpu N] [--svc-us N] "
			     "[--gap-us N] [--work-us N] [--sync-mode]",
			     argv[0]);
		}
	}
	if (loops > UINT64_MAX / workers)
		errx(EXIT_FAILURE, "worker count times loops overflows");
	total = loops * workers;
	children = calloc(workers, sizeof(*children));
	if (!children)
		err(EXIT_FAILURE, "calloc");
	if (pipe(start_pipe) || pipe(ready_pipe))
		err(EXIT_FAILURE, "pipe");

	listener = make_listener();
	if (sync_mode &&
	    ioctl(listener, SECCOMP_IOCTL_NOTIF_SET_FLAGS,
		  SECCOMP_USER_NOTIF_FD_SYNC_WAKE_UP))
		err(EXIT_FAILURE, "set synchronous wake flag");

	for (w = 0; w < workers; w++) {
		children[w] = fork();
		if (children[w] < 0)
			err(EXIT_FAILURE, "fork");
		if (children[w] == 0) {
			close(listener);
			close(start_pipe[1]);
			close(ready_pipe[0]);
			write_byte(ready_pipe[1]);
			read_byte(start_pipe[0]);
			for (i = 0; i < loops; i++) {
				if (syscall(__NR_gettid) != INT_MAX)
					_exit(2);
				if (work_us && i + 1 < loops)
					busy_wait_us(work_us);
			}
			_exit(0);
		}
		if (worker_cpu >= 0)
			pin_task(children[w], worker_cpu, "worker");
	}
	if (listener_cpu >= 0)
		pin_task(0, listener_cpu, "listener");
	close(start_pipe[0]);
	close(ready_pipe[1]);
	for (w = 0; w < workers; w++)
		read_byte(ready_pipe[0]);
	close(ready_pipe[0]);

	if (clock_gettime(CLOCK_MONOTONIC, &start))
		err(EXIT_FAILURE, "clock_gettime start");
	for (w = 0; w < workers; w++)
		write_byte(start_pipe[1]);
	close(start_pipe[1]);

	for (i = 0; i < total; i++) {
		struct seccomp_notif req = {0};
		struct seccomp_notif_resp resp = {0};
		int rc;

		do {
			rc = ioctl(listener, SECCOMP_IOCTL_NOTIF_RECV, &req);
		} while (rc < 0 && errno == EINTR);
		if (rc < 0)
			err(EXIT_FAILURE, "SECCOMP_IOCTL_NOTIF_RECV");
		if (req.data.nr != __NR_gettid)
			errx(EXIT_FAILURE, "unexpected syscall: %d", req.data.nr);
		if (svc_us)
			busy_wait_us(svc_us);
		resp.id = req.id;
		resp.val = INT_MAX;
		do {
			rc = ioctl(listener, SECCOMP_IOCTL_NOTIF_SEND, &resp);
		} while (rc < 0 && errno == EINTR);
		if (rc < 0)
			err(EXIT_FAILURE, "SECCOMP_IOCTL_NOTIF_SEND");
		if (gap_us && i + 1 < total)
			busy_wait_us(gap_us);
	}
	for (w = 0; w < workers; w++) {
		int status;
		if (waitpid(children[w], &status, 0) != children[w] ||
		    !WIFEXITED(status) || WEXITSTATUS(status) != 0)
			errx(EXIT_FAILURE, "worker %u failed", w);
	}
	if (clock_gettime(CLOCK_MONOTONIC, &stop))
		err(EXIT_FAILURE, "clock_gettime stop");
	close(listener);
	free(children);

	seconds = (stop.tv_sec - start.tv_sec) +
		  (stop.tv_nsec - start.tv_nsec) / 1000000000.0;
	printf("total_time_sec,%.6f\n", seconds);
	printf("usecs_per_op,%.6f\n", seconds * 1000000.0 / total);
	printf("ops_per_sec,%.3f\n", total / seconds);
	return 0;
}
