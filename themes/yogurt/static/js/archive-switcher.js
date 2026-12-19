(() => {
    const current = location.pathname.split("/")[2];
    const host = document.createElement("aside");
    host.setAttribute("aria-label", "Website versions");
    const root = host.attachShadow({ mode: "open" });
    root.innerHTML = `
        <style>
            :host {
                all: initial;
                position: fixed;
                z-index: 2147483647;
                bottom: max(16px, env(safe-area-inset-bottom));
                right: max(16px, env(safe-area-inset-right));
                font: 500 14px/1.4 system-ui, sans-serif;
                color: #322f2d;
            }
            summary, nav {
                background: #faf9f6;
                border: 1px solid #dedbd4;
                box-shadow: 0 4px 20px #13172229;
            }
            summary {
                cursor: pointer;
                padding: 11px 16px;
                list-style: none;
                border-radius: 24px;
            }
            summary::-webkit-details-marker { display: none; }
            summary::after { content: " ▴"; }
            details[open] summary::after { content: " ▾"; }
            nav {
                display: grid;
                gap: 5px;
                position: absolute;
                bottom: calc(100% + 8px);
                right: 0;
                width: 206px;
                max-height: calc(100dvh - 104px);
                overflow: auto;
                padding: 6px;
                border-radius: 16px;
            }
            a { display: block; padding: 11px; color: inherit; text-decoration: none; border-radius: 10px; }
            a:first-child { color: #28455f; font-weight: 700; }
            a:hover, a:focus-visible { background: #ece9e3; }
            a[aria-current] { background: #28455f; color: #fff; font-weight: 600; }
        </style>
        <details>
            <summary>Themes · ${current}</summary>
            <nav aria-label="Switch theme">
                <a href="/">Yogurt · Current home</a>
                <a href="/versions/v6/">v6 · July</a>
                <a href="/versions/v5/">v5 · Sylvie</a>
                <a href="/versions/v4/">v4 · Chloe</a>
                <a href="/versions/v2/">v2 · osu! Theme</a>
                <a href="/versions/v1/">v1 · The Beginning</a>
            </nav>
        </details>`;
    root.querySelector(`a[href="/versions/${current}/"]`)?.setAttribute("aria-current", "true");
    const menu = root.querySelector("details");
    document.addEventListener("click", event => {
        if (event.target !== host) menu.open = false;
    });
    document.addEventListener("keydown", event => {
        if (menu.open && event.key === "Escape") {
            menu.open = false;
            root.querySelector("summary").focus();
        }
    });
    document.body.append(host);
})();
