(() => {
    const snapshot = "/hcmus-news.json";
    const local = ["localhost", "127.0.0.1", "[::1]"].includes(location.hostname);
    const url = local ? snapshot : document.currentScript.dataset.feed || snapshot;
    const source = document.getElementById("news-source");
    const items = document.getElementById("news-items");
    const more = document.getElementById("news-more");
    const status = document.getElementById("hcmus-fit-status");
    const entry = document.getElementById("news-entry");
    const date = new Intl.DateTimeFormat("vi-VN", { timeZone: "Asia/Ho_Chi_Minh" });
    let feeds = [];
    let limit = 10;

    function render() {
        const posts = feeds.filter(f => !source.value || f.key === source.value)
            .flatMap(f => f.posts.map(p => ({ ...p, source: f.name })))
            .sort((a, b) => Date.parse(b.date) - Date.parse(a.date));
        items.replaceChildren();
        for (const post of posts.slice(0, limit)) {
            const article = entry.content.firstElementChild.cloneNode(true);
            const link = article.querySelector("a");
            link.href = post.link;
            link.textContent = post.title;
            article.querySelector("span").textContent = post.source;
            const time = article.querySelector("time");
            time.dateTime = post.date;
            time.textContent = date.format(new Date(post.date));
            items.append(article);
        }
        more.hidden = posts.length <= limit;
        if (!posts.length) items.textContent = "Chưa có tin từ nguồn này.";
    }

    function show(data) {
        const selected = source.value;
        feeds = data;
        source.replaceChildren(new Option("Tất cả nguồn tin", ""));
        for (const f of feeds) source.add(new Option(f.name + (f.stale ? " (chưa cập nhật)" : ""), f.key));
        source.value = selected;
        render();
    }

    async function read(path) {
        const response = await fetch(path, { cache: "no-cache", signal: AbortSignal.timeout(12000) });
        if (!response.ok) throw new Error(response.status);
        const data = await response.json();
        if (!Array.isArray(data) || !data.length || !data.every(f => Array.isArray(f.posts) &&
            f.posts.every(p => /^https?:\/\/(?:[\w-]+\.)*hcmus\.edu\.vn\//i.test(p.link) &&
                Number.isFinite(Date.parse(p.date))))) throw new Error("Invalid news");
        return data;
    }

    async function update() {
        try {
            const data = await read(url);
            show(data);
            const stale = data.filter(f => f.stale).length;
            status.textContent = stale ? stale + " nguồn chưa cập nhật" : "";
        } catch {
            if (!feeds.length && url !== snapshot) {
                try { show(await read(snapshot)); } catch {}
            }
            status.textContent = feeds.length ? "Đang hiển thị dữ liệu dự phòng" : "Không tải được tin";
        }
    }

    source.onchange = () => { limit = 10; render(); };
    more.onclick = () => { limit += 10; render(); };
    update();
    setInterval(update, 10 * 60 * 1000);
})();
