def load_input(day: int, file: str) -> str:
    document_path = f"inputs/day{day:0>2}/{file}.txt"
    return str(open(document_path).read())


def product(nums: list[int]) -> int:
    if len(nums) == 1:
        return nums[0]
    m1, *rem_nums = nums
    return m1 * product(rem_nums)
