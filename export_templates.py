#!/usr/bin/env python3
"""Export the email templates kept by Postorius into Mailman core's template
directory, so that Mailman core no longer needs the web UI to send mail.

Templates edited in Postorius live in the Postorius database, and Mailman
core fetches them from Postorius over HTTP. When the web UI is down, those
fetches fail and mail for the affected lists stops going out. Mailman core
can read the same templates from files on its own:

    TEMPLATE_DIR/lists/<list-id>/<language>/<name>.txt
    TEMPLATE_DIR/domains/<mail-host>/<language>/<name>.txt
    TEMPLATE_DIR/site/<language>/<name>.txt

This script reads the templates as CSV on stdin and writes them out in that
layout, overwriting existing files, so it is safe to run again. Unlike the
other scripts here, it does not use the REST API. The Postorius database is
left unchanged.

Run the steps below as root, from this directory:

 1. Find the Postorius database (usually mailman3web):

      sudo -u postgres psql -l

 2. Export the templates. psql reads the database as postgres. The script,
    started as root, switches to the list user before it writes anything.
    psql may warn that it cannot change directory, which is harmless. Try a
    scratch directory such as /tmp/templates first, then use template_dir
    from mailman.cfg (/var/lib/mailman3/templates on Debian):

      sudo -u postgres psql -d mailman3web -c "COPY (SELECT context,
          identifier, language, name, data FROM postorius_emailtemplate)
          TO STDOUT WITH (FORMAT csv, ENCODING 'UTF8')" |
        ./export_templates.py /var/lib/mailman3/templates

 3. Mailman core reads a file only when no template URL is registered for
    that template name, so remove the URLs that Postorius registered:

      sudo -u list mailman shell
      >>> from mailman.config import config
      >>> from mailman.model.template import Template
      >>> store = config.db.store
      >>> for t in store.query(Template).filter(Template.uri.contains('/postorius/')).all():
      ...     store.delete(t)
      ...
      >>> config.db.commit()

    No restart is needed.

 4. Review the files. Placeholders such as ${hyperkitty_url} stay as they
    are while the HyperKitty archiver is disabled.

To install a template by hand instead, such as one from tpl/ (see
tpl/README.md), write it as list and then do step 3:

      sudo -u list mkdir -p TEMPLATE_DIR/domains/<mail-host>/<language>
      sudo -u list tee TEMPLATE_DIR/domains/<mail-host>/<language>/<name>.txt < FILE > /dev/null
"""

import argparse
import csv
import os
import pwd
import sys

# Mailman core's template subdirectory for each Postorius template context
CONTEXT_DIRS = {"list": "lists", "domain": "domains", "site": "site"}

# The user Mailman core runs as on Debian, and who owns its template directory
MAILMAN_USER = "list"

# Switches from root to the given user. Root must not write into a directory
# that a less privileged user owns: a symlink planted there would redirect
# the writes anywhere.
def switch_user(name):
    user = pwd.getpwnam(name)
    os.setgroups([])
    os.setgid(user.pw_gid)
    os.setuid(user.pw_uid)

# Returns value if it is safe to use as a single path component.
def path_part(value):
    if not value or value.startswith(".") or "/" in value:
        raise ValueError("unsafe path component: {!r}".format(value))
    return value

# Returns the path where Mailman core looks for the given template.
def template_path(template_dir, context, identifier, language, name):
    parts = [template_dir, CONTEXT_DIRS[context]]
    if context != "site":
        parts.append(path_part(identifier))
    parts += [path_part(language), path_part(name) + ".txt"]
    return os.path.join(*parts)

if __name__ == "__main__":

    # setup args
    parser = argparse.ArgumentParser(
        prog="export_templates.py", description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""This program comes with ABSOLUTELY NO WARRANTY.""")
    parser.add_argument("template_dir", help="Mailman core's template directory")
    args = parser.parse_args()

    if os.geteuid() == 0:
        switch_user(MAILMAN_USER)

    # write one file per row: context, identifier, language, name, data
    sys.stdin.reconfigure(encoding="utf-8", newline="")
    for context, identifier, language, name, data in csv.reader(sys.stdin):
        path = template_path(args.template_dir, context, identifier, language, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(data)
        print(path)
