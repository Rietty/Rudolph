from dataclasses import dataclass

from utils.decorators import benchmark


@dataclass
class Block:
    id: int  # Block ID, -1 for free space
    type: bool  # True for file, False for free space

    # Print blocks by having a `.` for free space and `#` for files.
    def __repr__(self) -> str:
        return f"{self.id}" if self.type else "."


def defragment_disk(blocks: list[Block]) -> None:
    left, right = 0, len(blocks) - 1

    while left < right:
        while left < len(blocks) and blocks[left].type:
            left += 1

        while right >= 0 and not blocks[right].type:
            right -= 1

        if left < right:
            blocks[left], blocks[right] = blocks[right], blocks[left]
            left += 1
            right -= 1


def super_defragment_disk(blocks: list[Block]) -> None:
    files: list[tuple[int, int, int]] = []
    start = 0
    while start < len(blocks):
        end = start
        while end < len(blocks) and blocks[end].id == blocks[start].id:
            end += 1
        if blocks[start].type:
            files.append((start, end - start, blocks[start].id))
        start = end

    for start, size, block_id in reversed(files):
        gap_start = 0
        while gap_start < start:
            if blocks[gap_start].type:
                gap_start += 1
                continue

            gap_end = gap_start
            while gap_end < start and not blocks[gap_end].type:
                gap_end += 1

            if gap_end - gap_start >= size:
                for i in range(size):
                    blocks[gap_start + i] = Block(id=block_id, type=True)
                    blocks[start + i] = Block(id=-1, type=False)
                break

            gap_start = gap_end


def calculate_checksum(blocks: list[Block]) -> int:
    checksum = 0
    for i, block in enumerate(blocks):
        if block.type:
            checksum += i * block.id
    return checksum


@benchmark
def part_a(data: list[Block]) -> int:
    defragment_disk(data)  # No return as we simply modify the list in place.
    return calculate_checksum(data)


@benchmark
def part_b(data: list[Block]) -> int:
    super_defragment_disk(data)  # No return as we simply modify the list in place.
    return calculate_checksum(data)


@benchmark
def parse(data: str) -> list[Block]:
    blocks: list[Block] = []
    is_file = True
    block_id = 0

    for char in data.strip():
        length = int(char)
        if is_file:
            for _ in range(length):
                blocks.append(Block(id=block_id, type=True))
            block_id += 1
        else:
            for _ in range(length):
                blocks.append(Block(id=-1, type=False))
        is_file = not is_file

    return blocks


test_data_a = """2333133121414131402"""

test_data_b = test_data_a
