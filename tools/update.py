"""Пхукетская область: обновление жителей. Запускает GitHub Actions, нужен только Python.

Что делает за один запуск:
  1. узнаёт число подписчиков Ютуба, ТикТока, Инстаграма и Телеграма;
  2. считает виллы (репосты и лайки) и пальмы (комментарии), вписывает ники комментаторов;
  3. отвечает тем, кто написал боту прописки, и по расписанию шлёт сводку в канал.
Площадка не ответила: остаётся старое число, остальные обновляются.

Секреты (все необязательные): YT_API_KEY, IG_TOKEN, TG_BOT_TOKEN.
"""
import hashlib, json, os, re, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PER = 20
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0 Safari/537.36"
NAMES = {"инста": "instagram", "тик": "tiktok", "ютуб": "youtube", "теле": "telegram", "тг": "telegram", "insta": "instagram", "tik": "tiktok", "you": "youtube", "tele": "telegram"}
BAD = ("хуй", "хуе", "пизд", "ебат", "ебан", "пидор", "шлюх", "fuck", "porn", "xxx", "hitler", "nazi", "casino", "1xbet")

env = lambda k: (os.environ.get(k) or "").strip()
read = lambda f: json.loads((ROOT / f).read_text(encoding="utf-8"))
hide = lambda nick: hashlib.sha256(nick.lower().encode()).hexdigest()[:20]


def write(f, x):
    (ROOT / f).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def http(url, data=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, "Accept-Language": "ru,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def api(url, **q):
    return json.loads(http(url + "?" + urllib.parse.urlencode(q)))


def num(s):  # «26», «1,2 тыс.», «3.4K», «1 млн»
    m = re.search(r"([\d\s\u00a0\u202f]+(?:[.,]\d+)?)\s*(тыс|млн|K|M)?", s, re.I)
    raw = re.sub(r"\s", "", m.group(1))
    k = {"тыс": 1e3, "k": 1e3, "млн": 1e6, "m": 1e6}.get((m.group(2) or "").lower())
    return round(float(raw.replace(",", ".")) * k) if k else int(re.sub(r"\D", "", raw))


# ---------- площадки: каждая отдаёт словарь subs / villas / palms / nicks ----------
def ours(cfg, title, date, start):
    return date[:10] >= start and any(w in title.lower() for w in cfg["слова_в_названии_видео"])


def youtube(cfg, st):
    start = (datetime.fromisoformat(st["start"]) - timedelta(days=1)).strftime("%Y-%m-%d")
    per = cfg["лайков_на_виллу"]
    key, base = env("YT_API_KEY"), "https://www.googleapis.com/youtube/v3/"
    if key:
        c = api(base + "channels", part="statistics,contentDetails", forHandle=cfg["youtube"], key=key)["items"][0]
        out = {"subs": int(c["statistics"]["subscriberCount"])}
        up = c["contentDetails"]["relatedPlaylists"]["uploads"]
        ids, page = [], ""
        for _ in range(10):
            r = api(base + "playlistItems", part="contentDetails", playlistId=up, maxResults=50, key=key, **({"pageToken": page} if page else {}))
            ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
            page = r.get("nextPageToken")
            if not page:
                break
        likes = comm = 0
        mine = set()
        for i in range(0, len(ids), 50):
            for v in api(base + "videos", part="snippet,statistics", id=",".join(ids[i:i + 50]), key=key).get("items", []):
                if ours(cfg, v["snippet"]["title"], v["snippet"]["publishedAt"], start):
                    mine.add(v["id"])
                    likes += int(v["statistics"].get("likeCount", 0))
                    comm += int(v["statistics"].get("commentCount", 0))
        out.update(villas=likes // per, palms=comm, nicks=[])
        try:
            r = api(base + "commentThreads", part="snippet", allThreadsRelatedToChannelId=c["id"], maxResults=100, order="time", key=key)
            for t in reversed(r.get("items", [])):
                s = t["snippet"]["topLevelComment"]["snippet"]
                if t["snippet"].get("videoId") in mine and s.get("authorChannelId", {}).get("value") != c["id"]:
                    out["nicks"].append((s["authorDisplayName"].lstrip("@"), s["publishedAt"], s.get("textOriginal", "")))
        except Exception as e:  # noqa: BLE001
            print("  комментарии Ютуба:", e)
        return out
    # без ключа: открытая страница канала
    h = http(f"https://www.youtube.com/@{cfg['youtube']}/shorts?hl=ru&persist_hl=1")
    n = r'"(\d[\d\s\u00a0\u202f.,]*(?:тыс\.?|млн|K|M)?)[\s\u00a0]*(?:подписчик(?:а|ов)?|subscribers?)'
    # строка шапки канала: «26 подписчиков, 12 видео». Названия роликов вроде «1 подписчик-1 житель» не подходят
    m = re.search(n + r',[\s\u00a0]*[\d.,\s\u00a0]+(?:тыс\.?|млн|K|M)?[\s\u00a0]*(?:видео|videos?)', h) or re.search(n + '"', h)
    out = {"subs": num(m.group(1))}
    likes, seen = 0, 0
    for vid in list(dict.fromkeys(re.findall(r'"/shorts/([\w-]{11})"', h)))[:40]:
        p = http(f"https://www.youtube.com/shorts/{vid}?hl=ru")
        t = re.search(r"<title>([^<]*)", p)
        d = re.search(r'"publishDate":"([^"]+)"', p)
        if t and d and ours(cfg, t.group(1), d.group(1), start):
            n = re.search(r'"likeCount":"?(\d+)', p)
            if n:
                likes += int(n.group(1))
                seen += 1
    if seen:
        out["villas"] = likes // per
    return out


def tiktok(cfg, st):
    h = http(f"https://www.tiktok.com/@{cfg['tiktok']}")
    return {"subs": int(re.search(r'"followerCount":(\d+)', h).group(1))}


def instagram(cfg, st):
    tok = env("IG_TOKEN")
    if tok:
        g = "https://graph.instagram.com/v23.0/"
        out = {"subs": api(g + "me", fields="followers_count", access_token=tok)["followers_count"], "nicks": []}
        palms = reposts = 0
        for m in api(g + "me/media", fields="id,timestamp,comments_count", limit=50, access_token=tok).get("data", []):
            if m["timestamp"][:10] < st["start"]:
                continue
            palms += m.get("comments_count", 0)
            try:
                reposts += api(f"{g}{m['id']}/insights", metric="reposts", access_token=tok)["data"][0]["values"][0]["value"]
            except Exception as e:  # noqa: BLE001
                print("  репосты:", e)
            try:
                for c in reversed(api(f"{g}{m['id']}/comments", fields="username,text,timestamp", limit=50, access_token=tok).get("data", [])):
                    if c.get("username") and c["username"] != cfg["instagram"]:
                        out["nicks"].append((c["username"], c["timestamp"], c.get("text", "")))
            except Exception as e:  # noqa: BLE001
                print("  комментарии:", e)
        out.update(palms=palms, villas=reposts)
        return out
    h = http(f"https://www.instagram.com/{cfg['instagram']}/")
    m = re.search(r'content="[^"]*?подписчик\w*:\s*([\d\s\u00a0.,]+(?:тыс|млн|K|M)?)', h) or re.search(r'content="([\d.,]+[KM]?) Followers', h)
    return {"subs": num(m.group(1))}


def bot(method, **q):
    r = json.loads(http(f"https://api.telegram.org/bot{env('TG_BOT_TOKEN')}/{method}", urllib.parse.urlencode(q).encode()))
    return r["result"]


def telegram(cfg, st):
    ch = cfg["telegram"].lstrip("@")
    if not ch:
        raise LookupError("канал не указан в config.json")
    if env("TG_BOT_TOKEN"):
        return {"subs": max(0, bot("getChatMemberCount", chat_id="@" + ch) - 1)}  # минус сам бот
    m = re.search(r'tgme_page_extra">\s*([\d\s\u00a0]+)', http("https://t.me/" + ch))
    return {"subs": num(m.group(1))}


# ---------- жители ----------
def clean(nick):
    nick = nick.strip().lstrip("@")
    return nick if re.fullmatch(r"[\w.\-]{2,32}", nick) and not any(b in nick.lower() for b in BAD) else None


def assign(d, q, nick, date):
    """Ник получает первую квартиру без имени. Нет свободных: ждёт в очереди следующих подписчиков."""
    nick = clean(nick)
    if not nick or hide(nick) in q["hidden"]:
        return None
    for n, r in d["nicks"].items():
        if r["nick"].lower() == nick.lower():
            return int(n)
    line = q["queue"].setdefault(d["id"], [])
    n = next((i for i in range(1, d["subs"] + 1) if str(i) not in d["nicks"]), None)
    if n is None:
        if nick.lower() not in [x["nick"].lower() for x in line]:
            line.append({"nick": nick, "date": date[:10]})
        return None
    d["nicks"][str(n)] = {"nick": nick, "date": date[:10]}
    q["queue"][d["id"]] = [x for x in line if x["nick"].lower() != nick.lower()]
    return n


def remove(d, q, nick):
    nick = nick.strip().lstrip("@").lower()
    d["nicks"] = {n: r for n, r in d["nicks"].items() if r["nick"].lower() != nick}
    q["queue"][d["id"]] = [x for x in q["queue"].get(d["id"], []) if x["nick"].lower() != nick]
    if hide(nick) not in q["hidden"]:
        q["hidden"].append(hide(nick))


def settle(d, q):
    """Подписчиков стало меньше: жители с ником переезжают в свободные квартиры. Потом заселяем очередь."""
    for n in sorted((int(k) for k in d["nicks"] if int(k) > d["subs"])):
        free = next((i for i in range(1, d["subs"] + 1) if str(i) not in d["nicks"]), None)
        if free:
            d["nicks"][str(free)] = d["nicks"].pop(str(n))
    for x in list(q["queue"].get(d["id"], [])):
        if assign(d, q, x["nick"], x["date"]) is None:
            break
    d["nicks"] = dict(sorted(d["nicks"].items(), key=lambda kv: int(kv[0])))


def which(word):
    return next((v for k, v in NAMES.items() if word.lower().startswith(k)), None)


def manual(D, q, day):
    """Поля формы «Run workflow»."""
    for k in D:
        v = env("SET_" + k.upper())
        if v:
            D[k]["subs"] = int(re.sub(r"\D", "", v))
    for field, key in (("SET_VILLAS", "villas"), ("SET_PALMS", "palms")):
        for w, n in re.findall(r"([^\W\d_]+)\s*[:=]?\s*(\d+)", env(field)):
            if which(w):
                D[which(w)][key] = int(n)
    for field, fn in (("ADD_NICK", lambda d, n: assign(d, q, n, day)), ("DEL_NICK", lambda d, n: remove(d, q, n))):
        for part in env(field).split(","):
            w = part.split()
            if len(w) == 2 and which(w[0]):
                if field == "ADD_NICK":
                    q["hidden"] = [h for h in q["hidden"] if h != hide(w[1].lstrip("@"))]
                fn(D[which(w[0])], w[1])


def desk(cfg, D, q, day):
    """Паспортный стол: человек пишет боту /start и получает квартиру в Телеграмске."""
    d, ch = D["telegram"], "@" + cfg["telegram"].lstrip("@")
    ups = bot("getUpdates", timeout=0, allowed_updates='["message"]')
    for u in ups:
        m = u.get("message") or {}
        if m.get("chat", {}).get("type") != "private":
            continue
        nick, text = m["from"].get("username"), (m.get("text") or "").lower()
        if not nick:
            say = "У тебя не указано имя пользователя в Телеграме. Добавь его в настройках и снова нажми /start."
        elif "удал" in text:
            remove(d, q, nick)
            say = "Готово, убрал твой ник с карты."
        elif bot("getChatMember", chat_id=ch, user_id=m["from"]["id"])["status"] not in ("member", "administrator", "creator"):
            say = f"Прописку даём подписчикам. Подпишись на {ch} и снова нажми /start."
        else:
            q["hidden"] = [h for h in q["hidden"] if h != hide(nick)]
            n = assign(d, q, nick, day)
            say = f"Прописка готова! Телеграмск, дом {(n - 1) // PER + 1}, квартира {n}.\n{cfg['site']}#telegram-{n}" if n else "Квартиры закончились, ты первый в очереди. Заселим, как только достроим."
        try:
            bot("sendMessage", chat_id=m["chat"]["id"], text=say)
        except Exception as e:  # noqa: BLE001
            print("  бот не смог ответить:", type(e).__name__)
    if ups:
        bot("getUpdates", offset=ups[-1]["update_id"] + 1, timeout=0)


def pl(n, a, b, c):
    return a if n % 10 == 1 and n % 100 != 11 else b if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else c


def report(cfg, st, now):
    ds = [d for d in st["districts"] if d["url"]]
    n, up = sum(d["subs"] for d in ds), sum(d["subs"] - d["prev"] for d in ds)
    day = (now.date() - datetime.fromisoformat(st["start"]).date()).days
    L = [f"День {day}. В области {n} {pl(n, 'житель', 'жителя', 'жителей')}" + (f", за сутки +{up}" if up > 0 else "") + ".", ""]
    for d in sorted(ds, key=lambda d: d["prev"] - d["subs"]):
        g = d["subs"] - d["prev"]
        L.append(f"{d['name']}: {d['subs']}" + (f" (+{g})" if g > 0 else ""))
    near = min(ds, key=lambda d: (-d["subs"]) % PER or PER)
    left = (-near["subs"]) % PER or PER
    L += ["", f"Ближе всех к новому дому {near['name']}: осталось {left} {pl(left, 'квартира', 'квартиры', 'квартир')}.", "", f"Найти свою квартиру: {cfg['site']}"]
    return "\n".join(L)


def main():
    now = datetime.now(timezone(timedelta(hours=7)))
    day = now.strftime("%Y-%m-%d")
    cfg, st, hist, q = read("config.json"), read("data/state.json"), read("data/history.json"), read("data/queue.json")
    D = {d["id"]: d for d in st["districts"]}
    before = json.dumps([st["districts"], q], ensure_ascii=False, sort_keys=True)
    if cfg["telegram"]:
        D["telegram"]["url"] = "https://t.me/" + cfg["telegram"].lstrip("@")

    for name, fn in (("youtube", youtube), ("tiktok", tiktok), ("instagram", instagram), ("telegram", telegram)):
        d = D[name]
        try:
            r = fn(cfg, st)
        except Exception as e:  # noqa: BLE001
            print(f"{name}: не ответил ({type(e).__name__}), оставляю {d['subs']}")
            continue
        new = r["subs"]
        if d["subs"] >= 10 and new < d["subs"] * 0.7:
            print(f"{name}: {new} вместо {d['subs']} похоже на сбой, пропускаю")
            continue
        print(f"{name}: {d['subs']} -> {new}")
        d["subs"] = new
        for k in ("villas", "palms"):
            if k in r:
                d[k] = max(d[k], r[k])  # построенное не сносим
        for nick, date, text in r.get("nicks", []):
            remove(d, q, nick) if "удалить ник" in text.lower() else assign(d, q, nick, date)
    manual(D, q, day)
    if env("TG_BOT_TOKEN") and cfg["telegram"]:
        try:
            desk(cfg, D, q, day)
        except Exception as e:  # noqa: BLE001
            print("паспортный стол:", type(e).__name__)
    for d in D.values():
        settle(d, q)
        past = [k for k in sorted(hist) if k < day]
        d["prev"] = hist[past[-1]].get(d["id"], d["subs"]) if past else d["subs"]
    hist[day] = {k: d["subs"] for k, d in D.items()}
    if json.dumps([st["districts"], q], ensure_ascii=False, sort_keys=True) != before:
        st["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        write("data/state.json", st)
        write("data/queue.json", q)
    write("data/history.json", hist)
    if env("REPORT") == "1":
        text = report(cfg, st, now)
        print("\n" + text)
        if env("TG_BOT_TOKEN") and cfg["telegram"]:
            bot("sendMessage", chat_id="@" + cfg["telegram"].lstrip("@"), text=text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
