"""Vaibhavi & Shashank: daily tasks buddy app (Flet 0.28.3)"""
from datetime import date

import flet as ft
import requests

# ---------- SHARING SETUP (see instructions) ----------
DB_URL = "https://usdaily-b27c2-default-rtdb.firebaseio.com/"  # e.g. "https://your-project-default-rtdb.firebaseio.com"
SECRET = "usdaily//anna//chelli"

USERS = {
    "vaibhavi": {
        "name": "Vaibhavi", "emoji": "🌸", "colors": ["#FF7EB3", "#A66CFF"],
        "bg": "#FFF0F7", "accent": "#C2367F",
        "tasks": [
            ("4:45 AM", "⏰ Wake up, freshen up, tea/coffee"),
            ("5:00", "🍱 Make lunch"),
            ("5:30", "🧘‍♀️ Yoga/exercise, make bed"),
            ("5:45–6:15", "👗 Get ready"),
            ("6:30", "🚪 Leave home"),
            ("2:15 PM", "🏠 Come home, freshen up"),
            ("2:30–3:30", "🍛 Make and have lunch"),
            ("3:30–4:15", "🧺 Clean, rest, laundry"),
            ("4:15", "☕ Coffee/tea"),
            ("4:30–5:30", "📖 Revise"),
            ("5:30–6:30", "💻 DSA"),
            ("6:30–7:00", "🏃‍♀️ Exercise"),
            ("7:00–7:45", "📝 TA exam prep"),
            ("7:45–8:15", "🥗 Dinner and help chopping"),
            ("8:25–9:30", "🤖 AI / ML / DL"),
            ("9:30–10:00", "🛠️ Work on a project"),
            ("10:00 PM", "😴 Sleep"),
        ],
        "goals": ["🙅‍♀️ Didn't take a nap", "💧 Had 3 litres of water",
                  "🕊️ Skipped overthinking", "🥦 Avoided junk food"],
    },
    "shashank": {
        "name": "Shashank", "emoji": "🚀", "colors": ["#36D1DC", "#5B86E5"],
        "bg": "#EEF8FF", "accent": "#2563B8",
        "tasks": [
            ("5:15 AM", "⏰ Wake up"),
            ("Morning", "🛁 Freshen up, bath, pooja, cooking"),
            ("9:15", "🍳 Healthy breakfast and coffee"),
            ("After 9:15", "💼 Work"),
            ("11:30–12", "🍎 Fruits/healthy snack and vitamins"),
            ("3:00 PM", "🥗 Salad lunch"),
            ("4:30", "🍵 Tea"),
            ("4:30–5:30", "😌 Nap"),
            ("5:30–6:30", "🏋️ Exercise, refresh, 2nd tea"),
            ("6:30–7:00", "🪔 Meditation and pooja"),
            ("After 7", "📚 Study or work"),
            ("8:30–9:00", "🍲 Dinner"),
            ("10:00", "✨ Vitamins and skincare"),
            ("10:30", "🎧 Relaxation"),
            ("10:30–11", "😴 Sleep"),
        ],
        "goals": ["🥤 Didn't have coke", "📵 Didn't scroll",
                  "📚 Studied at least half an hour", "💧 Had 3 litres of water",
                  "🍔 Skipped junk food", "🕊️ Skipped overthinking"],
    },
}
MOODS = ["🥰 Happy", "😎 Great", "🙂 Okay", "😴 Tired", "😔 Low", "😤 Stressed"]
LEVELS = ["🌱 Starter", "💎 Premium", "👑 Super Premium", "🌟 VIP", "🏆 MVIP"]


def level_for(perfect_days):
    n = perfect_days // 5
    if n < len(LEVELS):
        return LEVELS[n]
    return f"🔥 MVIP Legend {n - len(LEVELS) + 2}"


def is_perfect(key, day):
    goals = day.get("goals", {})
    return all(goals.get(f"g{i}") for i in range(len(USERS[key]["goals"])))


def percent(key, day):
    u = USERS[key]
    total = len(u["tasks"]) + len(u["goals"])
    done = sum(map(bool, day.get("tasks", {}).values()))
    done += sum(map(bool, day.get("goals", {}).values()))
    return done / total


def main(page: ft.Page):
    page.title = "Us Daily"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 14

    store = page.client_storage
    state = {"me": store.get("vs.me"), "view": None, "note": ""}
    data = store.get("vs.data") or {"vaibhavi": {}, "shashank": {}}

    # ----- cloud -----
    def url(key):
        return f"{DB_URL.rstrip('/')}/{SECRET}/{key}.json"

    def sync():
        if not DB_URL:
            state["note"] = "Sharing is off. Add your Firebase URL in main.py."
            return
        me = state["me"]
        try:
            # PATCH adds/updates days and never deletes older history
            if data[me]:
                requests.patch(url(me), json=data[me], timeout=6).raise_for_status()
            for key in USERS:
                r = requests.get(url(key), timeout=6)
                r.raise_for_status()
                remote = r.json() or {}
                if key == me:
                    data[key] = {**remote, **data[key]}
                else:
                    data[key] = remote
            store.set("vs.data", data)
            state["note"] = "Synced 💞"
        except requests.RequestException:
            state["note"] = "Couldn't sync. Saved on this phone; tap refresh later."

    def save(today_data):
        me, today = state["me"], date.today().isoformat()
        data[me][today] = today_data
        store.set("vs.data", data)
        if DB_URL:
            try:
                requests.patch(url(me), json={today: today_data}, timeout=6).raise_for_status()
                state["note"] = "Synced 💞"
            except requests.RequestException:
                state["note"] = "Couldn't sync. Saved on this phone; tap refresh later."
        render()

    # ----- UI helpers -----
    def card(*controls, **kw):
        kw.setdefault("bgcolor", "#FFFFFF")
        return ft.Container(ft.Column(list(controls), spacing=6), padding=16,
                            border_radius=24, **kw)

    def title(text, color):
        return ft.Text(text, size=18, weight=ft.FontWeight.BOLD, color=color)

    def choose(key):
        state["me"] = state["view"] = key
        store.set("vs.me", key)
        sync()
        render()

    def show(key):
        state["view"] = key
        sync()
        render()

    def refresh(e):
        sync()
        render()

    def welcome():
        page.bgcolor = "#FFF5FB"
        page.controls = [ft.SafeArea(ft.Column([
            ft.Image(src="icon.jpg", width=140, height=140, border_radius=36,
                     fit=ft.ImageFit.COVER,
                     error_content=ft.Text("💞", size=70)),
            ft.Text("Who are you? 🎀", size=28, weight=ft.FontWeight.BOLD),
            *[ft.ElevatedButton(f"{u['emoji']} I'm {u['name']}", width=260, height=56,
                                bgcolor=u["colors"][1], color="#FFFFFF",
                                on_click=lambda e, k=k: choose(k))
              for k, u in USERS.items()],
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20))]
        page.update()

    def render():
        if not state["me"]:
            return welcome()
        key = state["view"]
        u, mine = USERS[key], key == state["me"]
        today = date.today().isoformat()
        day = data[key].get(today, {})
        accent = u["accent"]
        perfect = sum(is_perfect(key, d) for d in data[key].values())
        page.bgcolor = u["bg"]

        def toggle(group, item, value):
            new = {**day, group: {**day.get(group, {}), item: value}}
            save(new)

        def set_field(field, value):
            save({**day, field: value})

        header = ft.Container(
            ft.Column([
                ft.Row([
                    ft.Image(src="icon.jpg", width=54, height=54, border_radius=18,
                             fit=ft.ImageFit.COVER,
                             error_content=ft.Text("💞", size=34)),
                    ft.Column([
                        ft.Text(f"{u['name']} {u['emoji']}", size=26,
                                weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                        ft.Text(date.today().strftime("%A, %d %B"), color="#FFFFFF"),
                    ], spacing=0, expand=True),
                    ft.IconButton(ft.Icons.REFRESH, icon_color="#FFFFFF",
                                  tooltip="Refresh", on_click=refresh),
                ]),
                ft.Text(f"{level_for(perfect)}   {perfect} perfect days",
                        color="#FFFFFF", size=16, weight=ft.FontWeight.BOLD),
                ft.Text(f"{5 - perfect % 5} more to level up ✨", color="#FFFFFF"),
                ft.ProgressBar(value=(perfect % 5) / 5, color="#FFE66D",
                               bgcolor="#55FFFFFF", bar_height=10, border_radius=8),
            ]),
            gradient=ft.LinearGradient(begin=ft.alignment.top_left,
                                       end=ft.alignment.bottom_right,
                                       colors=u["colors"]),
            padding=18, border_radius=28)

        switch = ft.Row([
            ft.ElevatedButton(
                f"{x['emoji']} {x['name']}", expand=True,
                bgcolor=accent if k == key else "#FFFFFF",
                color="#FFFFFF" if k == key else accent,
                on_click=lambda e, k=k: show(k))
            for k, x in USERS.items()])

        together = [title("Today, together 💞", accent)]
        for k, x in USERS.items():
            d = data[k].get(today, {})
            p = percent(k, d)
            badge = " 🏅" if is_perfect(k, d) else ""
            together += [
                ft.Text(f"{x['name']}: {p:.0%} done{badge}   {d.get('mood', '')}"),
                ft.ProgressBar(value=p, color=x["colors"][1], bgcolor="#EEEEEE",
                               bar_height=9, border_radius=8)]

        def checklist(group, labels):
            return [ft.Checkbox(
                label=text, value=bool(day.get(group, {}).get(f"{group[0]}{i}")),
                disabled=not mine, active_color=accent,
                on_change=lambda e, i=i: toggle(group, f"{group[0]}{i}", e.control.value))
                for i, text in enumerate(labels)]

        routine = []
        for (time, text), box in zip(u["tasks"], checklist("tasks", [t for _, t in u["tasks"]])):
            box.label = f"{text}\n{time}"
            routine.append(box)

        mood = card(
            title("How are you feeling today?", accent),
            ft.Row([ft.ElevatedButton(
                m, disabled=not mine,
                bgcolor=accent if day.get("mood") == m else u["bg"],
                color="#FFFFFF" if day.get("mood") == m else accent,
                on_click=lambda e, m=m: set_field("mood", m))
                for m in MOODS], wrap=True))

        badge = card(
            ft.Text("🏅 Daily badge unlocked!" if is_perfect(key, day)
                    else "🔒 Finish all milestones for today's badge",
                    size=16, weight=ft.FontWeight.BOLD),
            bgcolor="#FFF3B0" if is_perfect(key, day) else "#FFFFFF")

        stars = ft.Row([ft.IconButton(
            ft.Icons.STAR if i <= day.get("stars", 0) else ft.Icons.STAR_BORDER,
            icon_color="#FFB400", icon_size=34, disabled=not mine,
            on_click=lambda e, i=i: set_field("stars", i))
            for i in range(1, 6)], alignment=ft.MainAxisAlignment.CENTER, spacing=0)
        review = ft.TextField(
            label="Review your day 💌", value=day.get("review", ""),
            multiline=True, min_lines=2, read_only=not mine, border_radius=16)
        rating = [title("Rate your day ⭐", accent), stars, review]
        if mine:
            rating.append(ft.ElevatedButton(
                "Save review", bgcolor=accent, color="#FFFFFF",
                on_click=lambda e: set_field("review", review.value)))

        page.controls = [ft.SafeArea(ft.Column([
            header, switch, card(*together), mood,
            card(title("Milestones 🎯", accent), *checklist("goals", u["goals"])),
            badge,
            card(title("Routine 🗓️", accent), *routine),
            card(*rating),
            ft.Text(state["note"] if mine else f"👀 View only. {state['note']}",
                    color=accent),
        ], spacing=14, horizontal_alignment=ft.CrossAxisAlignment.STRETCH))]
        page.update()

    if state["me"]:
        state["view"] = state["me"]
        sync()
    render()


ft.app(target=main, assets_dir="assets")
