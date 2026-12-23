---
title: Install, Upgrade, and Uninstall BMForge
lang: en
locale: en-US
language_name: English
translation_key: bmforge-installing-bmforge
---

BMForge installs its engineering library, source templates, pages, model
and CMDB metadata under `/opt/prod/bmforge`. The library requires no Qt
runtime, Python virtual environment or database account. The
[desktop application]({{ site.baseurl }}{% link pages/bmforge-browser.md %})
has its own BMUml installer.

Run each command from a separate checkout. Preview the appropriate action
with `--check`. For the actual operation, run as root without `--check`.

```sh
scripts/install.sh --check
scripts/upgrade.sh --check
scripts/uninstall.sh --check
```

Install first. Upgrade an existing library installation to replace its
managed files. The ownership manifest protects unowned entries and the
version marker advances only after a successful copy. Removal preserves
unowned files and the externally administered model database.

## Existing desktop installations

The library installer refuses a desktop manifest before making changes.
Preserve the connection settings outside the installation. Verify the
BMUml browser separately. When the owner chooses to remove the old desktop,
use the original BMForge release's uninstaller from its source checkout.
Preview removal first. The new library installer never transfers or removes
an earlier desktop command, environment or configuration.
