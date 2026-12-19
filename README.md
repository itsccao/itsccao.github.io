# itsccao.github.io

A personal site where I write about what I’m learning and share the small web tools I build along the way.

## Build & Technologies

- **Static Site Generator**: [Hugo](https://gohugo.io)
- **Theme**: Yogurt
- **Hosting**: Cloudflare Pages

### HCMUS News

The HCMUS News workflow checks five feeds every ten minutes. It publishes changed data to `news.json` on the public `hcmus-news` branch with a `[CF-Pages-Skip]` commit prefix. Enable GitHub Actions and allow the workflow to write to this branch. Run it manually from Actions to initialize the branch immediately.

The production page checks GitHub every ten minutes and keeps the current results in memory if a request fails. Hugo server uses the bundled snapshot, which also serves as the production fallback on initial load. To refresh the snapshot locally, run `python3 scripts/hcmus_news.py themes/yogurt/static/hcmus-news.json` with Python 3.11 or newer before building Hugo.

### Assets Credit

| Asset Type | Source |
| :--- | :--- |
| **Header and heading font** | [Lora](https://github.com/cyrealtype/Lora-Cyrillic) |
| **Writing and interface font** | [Be Vietnam Pro](https://github.com/bettergui/BeVietnamPro) |
| **SVG** | [Reicon](https://reicon.dev/) |
| **SVG** | [Developer Icons](https://xandemon.github.io/developer-icons/) |
| **GitHub SVG** | [GitHub Brand Toolkit](https://brand.github.com/) |
| **Card & Favicon** | [H4L (pixiv)](https://www.pixiv.net/en/artworks/151217480) |

---

> [!NOTE]
> This project's code is licensed under the [GNU General Public License v3.0](./LICENSE). Third-party assets retain their own licenses.
