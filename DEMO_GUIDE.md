# Showing NetraScreen to your teacher

## Before you go (once)

1. In VS Code: **File > Open Folder** > `Documents/Django Project`. If asked, choose **Yes, I trust the authors**.
2. Press **Cmd+Shift+B**. Wait for `Starting development server at http://127.0.0.1:8431/`.
3. Open <http://localhost:8431> in the browser.
4. Run **Terminal > Run Task > 2. Run tests** and check it ends with `OK`.
5. If you do not have an admin login, run `.venv/bin/python manage.py createsuperuser`.

It works without internet: libraries, fonts and the model are all inside the folder.

## Five-minute walkthrough

| Step | Do this | Say this (syllabus unit) |
| --- | --- | --- |
| 1 | Show the folder tree | One project, four apps (I) |
| 2 | Open `netra/urls.py` and `screening/views.py` | URLs map to function views (II) |
| 3 | Show the home page, then `templates/site.html` | Template inheritance (III) |
| 4 | Sign in as `asha_meena`, pick a village | Authentication and sessions (VI) |
| 5 | Add a patient and leave consent unticked | Form validation and CSRF (IV) |
| 6 | Fix it, save, upload `demo_images/moderate_eye.jpg` | File upload, then the model runs |
| 7 | Show the result and move the map slider | Be honest: the map is weak evidence |
| 8 | While signed in as `asha_meena`, open `/review/queue/` | Permission denied, 403 page (VI) |
| 9 | Sign out, sign in as `dr_rao`, review the case | Groups and permissions (V, VI) |
| 10 | Open `/admin/`, then `screening/models.py` | Models, ForeignKey, admin (V) |
| 11 | Run the tests | Testing (III) |

Demo password for both users: see `accounts/management/commands/seed_demo.py`.

## If something goes wrong

| Problem | Fix |
| --- | --- |
| `That port is already in use` | A server is already running. Open the URL, or close the other terminal. |
| `No module named django` | You used the system Python. Use `.venv/bin/python`. |
| Page looks old or unstyled | Hard refresh with **Cmd+Shift+R**. |
| Result says demo mode | Model files are missing. Run `.venv/bin/python manage.py fetch_model`. |
| The custom 404 page does not appear | With `DEBUG` on, Django shows its debug page. This is expected; the tests cover the custom page. |

## Short answers for likely questions

- **Did you train the model?** No. It is a pretrained open-source model (MIT licence). My work is the Django application around it.
- **How accurate is it?** On my small check it flagged 20 of 21 referable eyes. The exact grade matched only 59% of the time, so it is a referral aid, not a diagnosis.
- **Why SQLite?** It needs no server and suits a prototype. The ORM lets me change the database in `settings.py`.
- **How are passwords stored?** Django stores salted hashes, never plain text.
