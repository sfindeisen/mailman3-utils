# Useful GNU Mailman3 templates

To be applied manually (on the domain level).

Mailman core reads templates from files in its template directory (`template_dir` in `mailman.cfg`, `/var/lib/mailman3/templates` on Debian), so no web UI is needed. Each file goes into `domains/<mail-host>/<language>/` there, under the template's own name: `list-member-regular-footer.pl.txt` becomes `pl/list:member:regular:footer.txt`.

Run the steps below as root, from this directory:

1. Install the files for your domain (`lists.example.com` here). They are written as the `list` user, who owns the template directory:

   ```shell
   D=/var/lib/mailman3/templates/domains/lists.example.com
   sudo -u list mkdir -p "$D/en" "$D/pl"
   sudo -u list tee "$D/en/list:member:regular:footer.txt" < list-member-regular-footer.en.txt > /dev/null
   sudo -u list tee "$D/en/list:member:digest:footer.txt"  < list-member-digest-footer.en.txt  > /dev/null
   sudo -u list tee "$D/pl/list:member:regular:footer.txt" < list-member-regular-footer.pl.txt > /dev/null
   sudo -u list tee "$D/pl/list:member:digest:footer.txt"  < list-member-digest-footer.pl.txt  > /dev/null
   ```

   For a single list, use `lists/<list-id>/` instead of `domains/<mail-host>/`; for all lists, use `site/`.

2. Mailman core reads a file only when no template URL is registered for that template name (for the list, its domain or the site), so remove the URLs that Postorius registered:

   ```
   sudo -u list mailman shell
   >>> from mailman.config import config
   >>> from mailman.model.template import Template
   >>> store = config.db.store
   >>> for t in store.query(Template).filter(Template.uri.contains('/postorius/')).all():
   ...     store.delete(t)
   ...
   >>> config.db.commit()
   ```

   This removes all of them, so any other template edited in Postorius falls back to Mailman's default; [export_templates.py](../export_templates.py) writes all of them out as files.

No restart is needed.
