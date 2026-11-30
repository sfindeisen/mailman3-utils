# Useful GNU Mailman3 templates

To be applied manually (on the domain level).

Mailman core reads templates from files in its template directory (`template_dir` in `mailman.cfg`, `/var/lib/mailman3/templates` on Debian), so no web UI is needed. Each file goes into `domains/<mail-host>/<language>/` there, under the template's own name: `list-member-regular-footer.pl.txt` becomes `pl/list:member:regular:footer.txt`. For example:

```shell
$ sudo install -D -m 644 -o list -g list tpl/list-member-regular-footer.pl.txt \
    '/var/lib/mailman3/templates/domains/lists.example.com/pl/list:member:regular:footer.txt'
```

A file is used only when no template URL is registered in Mailman core for that template name; [export_templates.py](../export_templates.py) shows how to remove the URLs Postorius registered.
