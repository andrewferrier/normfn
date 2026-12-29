from tests.base_test_classes import NormfnTestCase


class TestDirectArguments(NormfnTestCase):
    def test_targetfile_exists_with_force(self) -> None:
        filename = self.working_dir / "blah.txt"
        self.write_file(filename, "original")
        filename2 = self.working_dir / (self.get_date_prefix() + "blah.txt")
        self.write_file(filename2, "new")
        self.invoke_directly([filename], extra_params=["--force"])
        assert not filename.exists()
        assert filename2.exists()
        assert self.read_file(filename2) == "original"
        assert self.directory_file_count(self.working_dir) == 1

    def test_include_multiple_extensions_recursively(self) -> None:
        album = self.working_dir / "album"
        trip = album / "trip"
        self.touch(album / "lake-2024-01-02.jpg")
        self.touch(trip / "hill-2024-01-03.png")
        self.touch(trip / "notes.txt")
        self.touch(trip / ".hidden.jpg")

        self.invoke_directly(
            [album], extra_params=["-r", "--include", "*.jpg", "--include", "*.png"]
        )

        assert (album / "2024-01-02-lake.jpg").is_file()
        assert (trip / "2024-01-03-hill.png").is_file()
        assert (trip / "notes.txt").is_file()
        assert (trip / ".hidden.jpg").is_file()

    def test_exclude_takes_precedence_even_with_all(self) -> None:
        hidden = self.working_dir / ".lake-2024-01-02.jpg"
        thumbnail = self.working_dir / "thumb-lake.jpg"
        notes = self.working_dir / "notes.txt"
        for path in (hidden, thumbnail, notes):
            self.touch(path)

        self.invoke_directly(
            [hidden, thumbnail, notes],
            extra_params=["--all", "--exclude", "thumb-*", "--include", "*.jpg"],
        )

        assert (self.working_dir / "2024-01-02-.lake.jpg").is_file()
        assert thumbnail.is_file()
        assert notes.is_file()

    def test_exclude_skips_directories_and_their_contents(self) -> None:
        album = self.working_dir / "2024-01-01-album"
        self.touch(album / "private" / "photo.jpg")
        self.touch(album / "notes.txt")
        self.touch(album / "lake-2024-01-02.jpg")

        self.invoke_directly(
            [album], extra_params=["-r", "--exclude", "private", "--exclude", "*.txt"]
        )

        assert (album / "private" / "photo.jpg").is_file()
        assert (album / "notes.txt").is_file()
        assert (album / "2024-01-02-lake.jpg").is_file()
