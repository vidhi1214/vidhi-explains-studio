# Testing

The Java 21 example is compiled and run by OpenJDK source launch. Its expected stdout covers the first three reads, array length, the last element, empty array length, and exceptions for both negative and too-high indexes. The renderer aborts on an output mismatch or a referenced claim with a missing or unverified evidence record.

The rendering smoke test checks visual and audio stream properties, full-file decoding, subtitle bounds, and representative visual frames. Mac smoke testing is pending.

December 1, 2026 Linux result. The expected Java output matched and a deliberately unverified manifest was rejected. The 114.73-second export decoded successfully. FFprobe found 1920×1080 H.264 video and AAC audio. All 34 subtitle cues were ordered and within the video duration. The thumbnail is 1280×720. A sampled frame confirmed the out-of-bounds diagram and code are visible.
