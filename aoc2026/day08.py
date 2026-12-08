from aoc2026 import load_input


class PassPasswordWordGenerator:
    def __init__(self, seed_info: str):
        seed_raw, start_raw, len_raw = tuple(seed_info.splitlines())
        self.seed = seed_raw.split("Seed: ")[1]
        self.start_ix = int(start_raw.split("Password start: ")[1]) - 1
        self.pw_len = int(len_raw.split("Password length: ")[1])
        self.pw = ""

    def _get_step_and_step_ix(self, pw_ix: int) -> tuple[int, int]:
        # after N steps pw is len(seed) + Sum_1_N(k) = len(seed) + N(N+1)/2
        if pw_ix < len(self.seed):
            return 0, pw_ix
        delt = pw_ix - len(self.seed)
        # Quadratic forumula
        steps = (int((8 * delt + 1) ** 0.5) - 1) // 2
        step_ix = pw_ix - len(self.seed) - (steps * (steps + 1)) // 2
        return steps + 1, step_ix

    def _get_pw_at_ix(self, pw_ix: int) -> str:
        steps, pw_ix = self._get_step_and_step_ix(pw_ix)
        # Recursion relation, at step N, the k-th character is: 2N - 2 - k
        while steps > 0:
            prev_ix = 2 * steps - 2 - pw_ix
            steps, pw_ix = self._get_step_and_step_ix(prev_ix)
        return self.seed[pw_ix]

    def get_pass_password_word(self, ix_offset: int = 0) -> str:
        pw_word = ""
        for pw_ix in range(self.start_ix + ix_offset, self.start_ix + ix_offset + self.pw_len):
            pw_word += self._get_pw_at_ix(pw_ix)
        return pw_word


# Solution
test_gen = PassPasswordWordGenerator(load_input(8, "test"))
assert test_gen.get_pass_password_word() == "dceacbed"
assert test_gen.get_pass_password_word(100000000000000) == "edebcaac"
pw_generator = PassPasswordWordGenerator(load_input(8, "main"))
print(f"Part 1: {pw_generator.get_pass_password_word()}")
print(f"Part 2: {pw_generator.get_pass_password_word(100000000000000)}")
