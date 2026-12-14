#!/usr/bin/env python3
"""Exercise the actual installer target selector without touching /opt or services."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

INSTALLER = Path(__file__).with_name("install-extra.sh")

class TargetTests(unittest.TestCase):
    def detect(self, machine, elf="2 1", target=None):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            for cmd, source in {
                "uname": '#!/bin/sh\nprintf "%s\\n" "$TEST_MACHINE"\n',
                "od": '#!/bin/sh\nfor arg do last=$arg; done\ncase "$last" in /proc/[0-9]*/exe) ;; *) exit 98 ;; esac\nprintf "%s\\n" "$TEST_ELF"\n',
                "id": '#!/bin/sh\nexit 99\n',
                "curl": '#!/bin/sh\nexit 99\n',
            }.items():
                path = directory / cmd
                path.write_text(source)
                path.chmod(0o755)
            env = {**os.environ, "PATH": str(directory) + ":" + os.environ["PATH"],
                   "TEST_MACHINE": machine, "TEST_ELF": elf}
            cmd = ["sh", str(INSTALLER), "--print-target"]
            if target:
                cmd.extend(["--target", target])
            return subprocess.run(cmd, env=env, capture_output=True, text=True, check=False)

    def test_architectures(self):
        for machine, elf, target in [
            ("armv7l", "1 1", "armv7-unknown-linux-musleabihf"),
            ("armv6l", "1 1", "arm-unknown-linux-musleabihf"),
            ("armv5tel", "1 1", "armv5te-unknown-linux-musleabi"),
            ("i586", "1 1", "i586-unknown-linux-musl"),
            ("i686", "1 1", "i686-unknown-linux-musl"),
            ("riscv64", "2 1", "riscv64gc-unknown-linux-musl"),
            ("loongarch64", "2 1", "loongarch64-unknown-linux-musl"),
            ("ppc64le", "2 1", "powerpc64le-unknown-linux-musl"),
            ("ppc64", "2 2", "powerpc64-unknown-linux-musl"),
            ("mips", "1 2", "mips-unknown-linux-musl"),
            ("mips", "1 1", "mipsel-unknown-linux-musl"),
            ("mips64", "1 1", "mipsel-unknown-linux-musl"),
            ("mips64", "2 2", "mips64-unknown-linux-muslabi64"),
            ("mips64", "2 1", "mips64el-unknown-linux-muslabi64"),
            ("s390x", "2 2", "s390x-unknown-linux-musl"),
        ]:
            with self.subTest(machine=machine, elf=elf):
                result = self.detect(machine, elf)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), target)

    def test_fail_closed(self):
        for machine in ("i386", "i486", "x86_64", "aarch64", "unknown"):
            with self.subTest(machine=machine):
                self.assertNotEqual(self.detect(machine).returncode, 0)
        self.assertNotEqual(self.detect("mips", "invalid").returncode, 0)
        self.assertNotEqual(self.detect("mips", target="../bad").returncode, 0)

    def test_override(self):
        result = self.detect("armv7l", target="armv7-unknown-linux-musleabi")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "armv7-unknown-linux-musleabi")

if __name__ == "__main__":
    unittest.main()
