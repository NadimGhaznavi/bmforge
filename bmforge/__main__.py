"""Launch the BMForge browser or open a BMSMTP workspace."""

import argparse
import logging
from pathlib import Path
import sys

import pymysql

from bmforge.constants.DBMForge import DBMForge
from bmforge.constants.DDesktop import DDesktop
from bmforge.constants.DText import DText
from bmforge.interface.Configuration import Configuration
from bmforge.interface.DbMgr import DbMgr
from bmforge.interface.Localizer import Localizer
from bmforge.interface.UseCaseDb import UseCaseDb
from bmforge.interface.UseCasePage import UseCasePage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path,
                        default=Path(DBMForge.BASE_DIR) / "conf/bmforge.json")
    parser.add_argument("--project", type=Path, help="Open a BMSMTP checkout in the relay workspace")
    parser.add_argument("--language", default="en")
    parser.add_argument("--check", action="store_true",
                        help="Read the selected model without opening a window")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    localizer = Localizer(DDesktop.LOCALES_DIR)
    language = localizer.select(explicit=args.language)
    try:
        if args.project is not None:
            from bmforge.interface.RelayProject import RelayProject
            from bmforge.interface.RelayWindow import launch
            return launch(RelayProject(args.project), language, args.check)
        configuration = Configuration(args.config)
        with DbMgr(**configuration.database) as database:
            view = UseCaseDb(database).load(DDesktop.PROJECT_ID)
        html = UseCasePage(localizer, language).render(view)
    except (OSError, ValueError, pymysql.MySQLError) as error:
        parser.exit(1, localizer.text(DText.STARTUP_ERROR, locale=language, detail=error) + "\n")
    if args.check:
        print(localizer.text(DText.READY, locale=language, count=len(view.use_cases)))
        return 0
    from PySide6.QtWidgets import QApplication
    from bmforge.interface.BrowserWindow import BrowserWindow

    app = QApplication([sys.argv[0]])
    window = BrowserWindow(html, localizer, language)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
