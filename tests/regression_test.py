from pathlib import Path, PureWindowsPath
from textwrap import dedent

import polib

from redgettext import MessageExtractor, Options, POTFileManager
from tests.utils import FILENAME, get_extractor, get_test_potfile


def test_gettext_call_in_decorator_parameters_issue_6() -> None:
    source = """\
    class MyCog(commands.Cog):
        @app_commands.command(name="command", description=_("English description"))
        async def func(self):
            ...
    """
    extractor = get_extractor(dedent(source), Options())
    assert extractor.potfile_manager.current_potfile == get_test_potfile(
        polib.POEntry(msgid="English description", occurrences=[(FILENAME, 2)])
    )


def test_files_of_a_directory_processed_apart_share_its_potfile() -> None:
    potfile_manager = POTFileManager(Options())
    for name in ("cog/a.py", "cog/sub/b.py", "cog/c.py"):
        potfile_manager.set_current_file(Path(name))
        MessageExtractor.extract_messages(f'_("{name}")', potfile_manager)
    assert [e.msgid for e in potfile_manager.current_potfile] == ["cog/a.py", "cog/c.py"]


def test_occurrences_use_forward_slashes() -> None:
    potfile_manager = POTFileManager(Options())
    potfile_manager.set_current_file(PureWindowsPath("cog\\file.py"))
    MessageExtractor.extract_messages('_("text")', potfile_manager)
    assert potfile_manager.current_potfile[0].occurrences == [("cog/file.py", 1)]
