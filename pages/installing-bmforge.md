---
title: Install, Upgrade, and Uninstall BMForge
lang: en
locale: en-US
language_name: English
translation_key: bmforge-installing-bmforge
---

BMForge deploys its desktop browser, source toolkit, documentation, and CMDB
metadata under `/opt/prod/bmforge`. The browser uses an isolated Python runtime
and an externally provisioned MariaDB model database. The installer creates no
system service, database or scheduled job. The documentation website is
published separately through [GitHub Pages]({{ site.baseurl }}{% link pages/github-pages-publishing.md %}).

## Prepare the Checkout

Use Linux with Bash, GNU coreutils (`readlink`), Python 3.11 or newer and host
`venv`/`ensurepip` support.
Run from a separate BMForge checkout containing the intended release, such as
`/opt/dev/bmforge`. The scripts locate that checkout themselves and can be
invoked from another working directory. Review the release and keep local
changes separate from the version being deployed.

Install **BMUml 1.1.0** separately on the desktop host under
`/opt/prod/bmuml`. Installation and upgrade check its version marker and
local stylesheet, engine and script before changing BMForge. BMUml owns
these files and their licenses. Removing BMForge leaves them in place.

Prepare the model database and SELECT-only account, then the connection
configuration described in the [browser guide]({{ site.baseurl }}{% link pages/bmforge-browser.md %}).
Set its password environment variable before installation. The first install
copies the supplied non-secret configuration to `conf/bmforge.json`; upgrades
preserve the installed file. Dependencies and the actual model read must work
before the successful-version marker advances.

Inspect help or validate file deployment without making changes:

```sh
scripts/install.sh --help
scripts/install.sh --check --config conf/bmforge.json
```

An existing `/opt/prod/bmforge` without an ownership manifest is not automatically adopted. Inspect and reconcile that directory before installing.

## Install or Upgrade

For the first installation:

```sh
sudo --preserve-env=BMFORGE_DB_PASSWORD scripts/install.sh --config conf/bmforge.json
```

For an existing installation:

```sh
scripts/upgrade.sh --check
sudo --preserve-env=BMFORGE_DB_PASSWORD scripts/upgrade.sh
```

Installation can be repeated. Upgrade requires an existing managed installation.
Both copy the `bmforge/`, `templates/`, `pages/` and `model/` trees, the
browser launcher, lifecycle, metadata and release scripts, root documents,
site configuration, example connection settings and runtime requirements.
The test launcher, model and test dependencies stay in the checkout. The installer owns `.venv`, installs those requirements,
checks imports and reads the model through the deployed interpreter. Git
history, tests, caches, and compiled bytecode are not deployed. Obsolete
managed files are removed; unowned files are retained. A new source file that
would overwrite an unowned destination is rejected.

The installer deploys the executable launcher at
`/opt/prod/bmforge/scripts/bmforge` and creates the owned command
`/usr/local/bin/bmforge` pointing to it. Launch `bmforge` from a desktop session
with the password environment variable set. It uses the installed configuration
by default and always executes the installed `.venv` interpreter and code.

```sh
bmforge
bmforge --config /path/to/connection.json --check
```

Command ownership is recorded in `.installation-manifest.json`. Install and
upgrade refuse an unrelated file or link at the command path before changing
the installation. Repeated installation and upgrades reuse the owned command.
The installer verifies a model read through that command before publishing the
successful-version marker. `--check` creates no command or directories.

The installed constants are `/opt/prod/bmforge/bmforge/constants/DBMForge.py`. Verify them with:

```sh
python3 -B scripts/check-cmdb.py --name BMForge --root /opt/prod/bmforge bmforge/constants/DBMForge.py
```

Register `BMForge` in CMDB and scan applications to verify discovery. The local checker alone does not establish remote inventory access.

## Uninstall

From the separate source checkout:

```sh
scripts/uninstall.sh --check
sudo scripts/uninstall.sh
```

Uninstallation removes the owned `bmforge` command, manifest's managed files,
owned virtual environment and successful-version marker, then removes empty
managed directories. If the command has been replaced, uninstall stops before
removing the application or the replacement. The installed copy of the connection settings is removed. The original
operator file, external login, separately administered model database,
source checkout and hosted site are outside the installation. Both
`scripts/uninstall.sh --check` and `scripts/uninstall.sh --decommission --check`
show the inventory. The browser owns no external credentials to revoke.
Decommission still requires project-name confirmation. Reinstall using the
original configuration file. Unrelated files retain an empty ownership record.

If deployment fails, the script reports an error. It does not roll back files already copied. Inspect the installation before retrying; the ownership manifest accounts for partial copies, and `.deployment-version` records the last completed deployment when one exists.

---

[Back]({{ site.baseurl }}{% link index.md %})
