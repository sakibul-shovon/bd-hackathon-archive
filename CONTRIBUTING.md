# Contributing to bd-hackathon-archive

First off — thank you. This archive is only as good as the people who feed it, and every problem set you share saves someone else hours of digging through dead links. Whether this is your first-ever pull request or your five-hundredth, you're welcome here.

## Who can contribute?

Anyone. Students, alumni, organizers, judges, participants, or someone who just found an old problem PDF on their laptop. If you have a Bangladesh hackathon problem set, you can contribute it.

## What can you contribute?

- **Problem statement files** — PDFs, images (JPG/PNG), licensed Markdown, or supporting JSON (e.g. sample test cases), and original licensed challenge notebooks (`.ipynb`) placed inside the correct `problems/` folder
- **New hackathon folders** — if a hackathon isn't listed yet, add it
- **Corrections** — fix wrong or outdated info in the main [README.md](README.md) table

## Step-by-step contribution guide

1. **Fork** this repository.
2. **Navigate** to the correct `hackathons/[hackathon-name]/problems/` folder for the event you're contributing to.
3. **Drop your file(s) in** — PDF, JPG, PNG, Markdown, JSON or sanitized challenge notebooks (`.ipynb`) only.
4. **Follow the file naming convention** (see below).
5. **Submit a Pull Request** using the provided PR template.

That's it — no build steps, no dependencies, no CI to fight with. This is a documentation/archive repo.

## File naming rules

Keep names simple, lowercase, and hyphen-separated:

- `problem-a.pdf`
- `problem-b.png`
- `problem-c.jpg`
- `sample-cases.json`

If you know the problem's title, include it:

- `problem-a-matrix-rotation.pdf`

**No spaces, underscores, parentheses, or mixed case in filenames — use lowercase and hyphens instead.**

## Adding a new hackathon that doesn't exist yet

1. Create a new folder: `hackathons/[Hackathon-Name-Year]/problems/`
2. If the folder is empty for now, add a `.gitkeep` file inside `problems/` so Git tracks it.
3. Add a new row to the Hackathon Index table in the main [README.md](README.md).

Use a short per-hackathon `README.md` to summarize available rounds and identify the original source, especially when materials are incomplete or cannot be redistributed. Label such entries accurately in the root index. See [`hackathons/BUET-Hackathon-2026/README.md`](hackathons/BUET-Hackathon-2026/README.md) for an example.

## Permissions and provenance

- Only mirror content you have permission to redistribute. Public visibility alone does not establish a license; link to the official public source instead when rights are unclear.
- Credit the organizer or original author and preserve applicable license notices. Never apply the archive's MIT license to unrelated third-party content.
- Do not publish participant-only invitations, registration IDs, passwords, API keys, private datasets, personal information, solution notebooks, or notebook outputs containing private data.
- Do not publish restricted or current competition materials before authorized release. Mark incomplete entries clearly.
- Check existing files before adding a duplicate; keep explicitly corrected versions alongside historical versions when that is useful, with clear version labels.

## Share your contribution

Just contributed? Let people know — it helps the archive grow. Feel free to use this on LinkedIn:

> "Just contributed to bd-hackathon-archive — an open archive of Bangladesh hackathon problem sets! 🎉 Check it out: github.com/sakibul-shovon/bd-hackathon-archive #Bangladesh #OpenSource #Hackathon"

## Takedown requests

If you're an organizer and don't want your hackathon's problem statement listed here, open an issue and it'll be removed right away — no questions asked.

## Code of Conduct

Be respectful, be kind, and assume good intent — this project exists for everyone in the Bangladesh tech community, regardless of background or experience level. Harassment, discrimination, or disrespectful behavior of any kind won't be tolerated.
