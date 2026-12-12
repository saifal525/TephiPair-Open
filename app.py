# Copyright 2026 Saif Obaid Saif AlDarmaki
# SPDX-License-Identifier: Apache-2.0
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from metpy.plots import SkewT
from profiles import (
    Path,
    json,
    csv,
    math,
    np,
    mp,
    u,
    datetime,
    parse,
    scan,
    pair,
    diagnose,
)
import sys
from platformdirs import user_config_path

BASE = Path(__file__).resolve().parent
HOME = user_config_path("TephiPair", appauthor=False)
DEMO = BASE / "examples" / "Soundings"
MODES = ["Previous", "Same cycle", "Manual", "Single", "Cross station"]


CREDIT = "Saif AlDarmaki productions"


def utc_clock(dt):
    return (
        dt.time().isoformat(
            timespec="auto" if dt.second or dt.microsecond else "minutes"
        )
        + "Z"
    )


def xy(p, t):
    entropy = 300 * (np.log((273.15 + t) / 300) + (2 / 7) * np.log(1000 / p))
    return t + entropy, entropy - t


def panel(fig, n, i, title, rows, trace, kind, ghost, barbs, hodo):
    p, t, d, z, x, y = np.array(rows, float).T
    rect = (1, n, i + 1)
    if kind == "Skew-T":
        sk = SkewT(fig, subplot=rect, rotation=35)
        ax = sk.ax
        ax.set_ylim(max(1050, p.max()), min(100, p.min()))
        ax.set_xlim(-45, 50)
        sk.plot_dry_adiabats(alpha=0.19)
        sk.plot_moist_adiabats(alpha=0.2)
        sk.plot_mixing_lines(alpha=0.22)
        ax.set(xlabel="Temperature (°C)", ylabel="Pressure (hPa)")

        def tr(a, b):
            return b, a

        right = lambda a: (np.full_like(a, 0.965), a)
    else:
        ax = fig.add_subplot(*rect)
        tr = xy
        ax.set(
            xlim=(-100, 110),
            ylim=(-55, 215),
            aspect="equal",
            xlabel="Temperature (°C)  /  pressure (hPa)",
        )
        ax.set_xticks([])
        ax.set_yticks([])
        pp = np.geomspace(1100, 50, 80)
        tt = np.linspace(-100, 65, 100)
        for v in range(-100, 61, 10):
            ax.plot(*xy(pp, v), color="#9fb8c7", lw=0.5)
            ax.text(*xy(1000, v), str(v), fontsize=7, clip_on=True)
            s = 300 * np.log((273.15 + v) / 300)
            ax.plot(tt + s, s - tt, color="#ebbfad", lw=0.5)
        for v in [1000, 925, 850, 700, 600, 500, 400, 300, 250, 200, 150, 100]:
            a, b = xy(v, tt)
            ax.plot(a, b, color="#698698", lw=0.65)
            j = np.argmin(abs(a - 85))
            ax.text(a[j], b[j], str(v), fontsize=7, clip_on=True)
        for v in range(-10, 46, 5):
            ax.plot(
                *xy(pp, mp.moist_lapse(pp * u.hPa, v * u.degC, 1000 * u.hPa).m),
                color="#63aea0",
                lw=0.5,
            )
        right = lambda a: xy(a, np.interp(a, p[::-1], t[::-1]))
    if ghost:
        g = np.array(ghost, float).T
        ax.plot(*tr(g[0], g[1]), "--", color="#899ba8", lw=1)
    for v, c in [(d, "#a52b46"), (t, "#132537")]:
        ax.plot(*tr(p, v), color=c, lw=2)
    if trace:
        a, b = trace
        ax.plot(*tr(a, b), color="#1264df", lw=1.8)
        ax.plot(*tr(a[0], b[0]), "D", color="#1264df", ms=7)
    if barbs:
        ix = []
        for j in range(len(p)):
            if np.isfinite(x[j]) and (not ix or p[j] < 0.90 * p[ix[-1]]):
                ix.append(j)
        if ix:
            opts = {"transform": ax.get_yaxis_transform()} if kind == "Skew-T" else {}
            ax.barbs(*right(p[ix]), x[ix], y[ix], length=5, color="#386079", **opts)
    if hodo and np.isfinite(x).any():
        h = ax.inset_axes([0.03, 0.76, 0.21, 0.21])
        h.plot(x, y, color="#205489")
        h.grid(alpha=0.3)
        h.set_aspect("equal", adjustable="datalim")
        h.tick_params(labelsize=6)
        h.set_title("Wind · kt", fontsize=7)
    ax.set_title(title, loc="left", fontsize=10, weight="bold", color="#15384f", pad=10)
    return ax, np.array(tr(p, t)).T


def fmt(v):
    return "—" if v is None or not np.isfinite(v) else f"{v:.1f}"


class App:
    def __init__(self, w, home=HOME):
        self.w = w
        self.home = home
        home.mkdir(parents=True, exist_ok=True)
        self.file = home / "preferences.json"
        try:
            self.cfg = json.loads(self.file.read_text("utf8"))
        except (OSError, ValueError):
            self.cfg = {}
        self.groups = {}
        self.axes = {}
        self.drag = None
        self.custom = {}
        w.title(f"TephiPair   •   {CREDIT}")
        w.geometry("1320x900")
        w.minsize(980, 680)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TButton", padding=6, background="#e4eef4", foreground="#14374d"
        )
        style.configure(
            "Treeview", rowheight=23, background="#fafcfe", foreground="#17364a"
        )
        self.top = tk.Frame(w, bg="#102d42", padx=16, pady=10)
        self.top.pack(fill="x")
        tk.Label(
            self.top,
            text=f"TephiPair   /   {CREDIT}",
            font=("Arial", 12, "bold"),
            fg="white",
            bg="#102d42",
        ).pack(side="left", padx=10)

        commands = ttk.Frame(w)
        commands.pack(fill="x")

        def btn(parent, text, fn):
            ttk.Button(parent, text=text, command=fn).pack(side="left", padx=3)

        for label, fn in [
            ("Open Soundings Folder", self.choose),
            ("Explore Demo Soundings", lambda: self.open(DEMO)),
            ("Refresh", self.refresh),
            ("Load latest", self.latest),
            ("Swap", self.swap),
            ("Settings", self.settings),
            ("Guide", self.help),
        ]:
            btn(commands, label, fn)
        self.tools = ttk.Frame(w, padding=6)
        self.tools.pack(fill="x")

        def combo(values, width, fn, label=""):
            if label:
                ttk.Label(self.tools, text=label).pack(side="left", padx=3)
            c = ttk.Combobox(self.tools, values=values, width=width, state="readonly")
            c.pack(side="left", padx=2)
            if values:
                c.current(0)
            c.bind("<<ComboboxSelected>>", lambda e: fn())
            return c

        self.station = combo([], 17, self.latest)
        self.mode = combo(MODES, 13, self.latest)
        self.date = []
        self.time = []
        for i in range(2):
            self.date.append(combo([], 10, lambda j=i: self.manual(j, True), "AB"[i]))
            self.time.append(combo([], 8, lambda j=i: self.manual(j)))
        self.other = combo([], 15, self.latest)
        self.other.pack_forget()
        self.kind = combo(["Skew-T", "Tephigram"], 11, self.render)
        self.parcel = combo(
            ["Surface", "Mixed", "Most unstable"], 14, self.reset_parcel
        )
        for k in ("kind", "mode", "parcel"):
            if k in self.cfg:
                getattr(self, k).set(self.cfg[k])
        self.status = tk.StringVar(
            value="Choose a local folder or explore the two synthetic stations."
        )
        tk.Label(
            w,
            textvariable=self.status,
            bg="#daeff0",
            fg="#154c54",
            anchor="w",
            padx=15,
            pady=6,
        ).pack(fill="x")
        self.bottom = ttk.Frame(w)
        self.bottom.pack(side="bottom", fill="x")
        self.table = ttk.Treeview(
            w, columns=("Measure", "A", "B", "A − B"), show="headings", height=6
        )
        for k in self.table["columns"]:
            self.table.heading(k, text=k)
            self.table.column(k, anchor="center")
        self.table.tag_configure("odd", background="#edf4f8")
        scroll = ttk.Scrollbar(self.table, command=self.table.yview)
        scroll.place(relx=1, rely=0, relheight=1, anchor="ne")
        self.table.configure(yscrollcommand=scroll.set)
        self.table.pack(side="bottom", fill="x", padx=18, pady=5)
        self.fig = Figure(figsize=(12, 6), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=w)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.nav = NavigationToolbar2Tk(self.canvas, self.bottom, pack_toolbar=False)
        self.nav.pack(side="left")
        for item in self.nav.winfo_children():
            if (
                getattr(item, "cget", None)
                and isinstance(item, tk.Button)
                and item.cget("text") == "Save"
            ):
                item.pack_forget()
        self.nav.set_message = lambda msg: None
        self.nav.save_figure = self.export
        for txt, fn in [
            ("Export charts", self.export),
            ("Diagnostics CSV", self.csv),
            ("Scan report", self.report),
        ]:
            btn(self.bottom, txt, fn)
        self.hover = tk.StringVar()
        ttk.Label(self.bottom, textvariable=self.hover).pack(side="left")
        for event, fn in [
            ("button_press_event", self.press),
            ("motion_notify_event", self.motion),
            ("button_release_event", self.release),
        ]:
            self.canvas.mpl_connect(event, fn)
        w.bind("<F5>", lambda e: self.refresh())
        w.bind("<Control-o>", lambda e: self.choose())
        self.empty()
        if "--demo" in sys.argv:
            self.open(DEMO)
        elif self.cfg.get("recent"):
            self.open(Path(self.cfg["recent"][0]))

    def empty(self):
        self.axes = {}
        self.fig.clear()
        self.table.delete(*self.table.get_children())
        self.fig.text(
            0.5,
            0.58,
            "Explore the vertical atmosphere",
            ha="center",
            fontsize=22,
            color="#16374b",
        )
        self.fig.text(
            0.5,
            0.46,
            "Open a folder  ·  Compare two UTC observations  ·  Drag along the temperature trace to lift a parcel",
            ha="center",
            color="#497189",
        )
        self.canvas.draw_idle()

    def save(self):
        self.cfg.update(
            station=self.station.get(),
            mode=self.mode.get(),
            kind=self.kind.get(),
            parcel=self.parcel.get(),
        )
        self.file.write_text(json.dumps(self.cfg, ensure_ascii=False), "utf8")

    def choose(self):
        f = filedialog.askdirectory()
        if f:
            self.open(Path(f))

    def refresh(self):
        if hasattr(self, "root"):
            self.open(self.root)

    def open(self, root):
        self.root = root
        self.empty()
        self.status.set("Indexing local files…")
        self.w.update_idletasks()
        cache = self.cfg.setdefault("index", {})
        self.groups, self.errors = scan(
            root, cache, self.cfg.get("mapping"), self.cfg.get("layout", "Auto")
        )
        keys = sorted(self.groups)
        for box in [self.station, self.other, *self.date, *self.time]:
            box.set("")
            box["values"] = []
        if not keys:
            self.status.set(
                "No valid profiles. Check the folder, units and UTC times. See Scan report."
            )
            return
        self.cfg["recent"] = (
            [str(root)] + [s for s in self.cfg.get("recent", []) if s != str(root)]
        )[:6]
        self.station["values"] = keys
        self.station.set(
            self.cfg.get("station") if self.cfg.get("station") in keys else keys[0]
        )
        self.latest()

    def name(self, i):
        return (
            self.other.get()
            if i and self.mode.get() == "Cross station"
            else self.station.get()
        )

    def fill(self, i, dt):
        dates = sorted(self.groups[self.name(i)], reverse=True)
        self.date[i]["values"] = sorted(set(str(a.date()) for a in dates), reverse=True)
        self.date[i].set(str(dt.date()) if dt else "")
        self.time[i]["values"] = [
            utc_clock(a) for a in dates if dt and a.date() == dt.date()
        ]
        self.time[i].set(utc_clock(dt) if dt else "")

    def latest(self):
        if not self.groups:
            return
        self.custom = {}
        m = self.mode.get()
        self.other.pack_forget()
        a, b = pair(self.groups[self.station.get()], m)
        if m == "Cross station":
            keys = [k for k in self.groups if k != self.station.get()]
            if not keys:
                self.mode.set("Single")
                self.latest()
                self.status.set("Cross station requires a second station.")
                return
            self.other["values"] = keys
            if self.other.get() not in keys:
                self.other.current(0)
            self.other.pack(side="left", before=self.date[1])
            b = max(self.groups[self.other.get()])
        self.fill(0, a)
        self.fill(1, b)
        self.render()

    def manual(self, i, date=False):
        if not self.groups:
            return
        if self.mode.get() != "Cross station":
            self.mode.set("Manual")
        if date:
            self.fill(
                i,
                max(
                    t
                    for t in self.groups[self.name(i)]
                    if str(t.date()) == self.date[i].get()
                ),
            )
        self.reset_parcel()

    def selected(self, i):
        if self.time[i].get():
            return datetime.fromisoformat(
                self.date[i].get() + "T" + self.time[i].get().removesuffix("Z")
            )

    def swap(self):
        a, b = self.selected(0), self.selected(1)
        if not b:
            return
        if self.mode.get() == "Cross station":
            x, y = self.name(0), self.name(1)
            self.station.set(y)
            self.other["values"] = [k for k in self.groups if k != y]
            self.other.set(x)
        else:
            self.mode.set("Manual")
        self.fill(0, b)
        self.fill(1, a)
        self.reset_parcel()

    def reset_parcel(self):
        self.custom = {}
        self.render()

    def render(self):
        if not self.groups:
            return
        self.empty()
        a, b = self.selected(0), self.selected(1)
        dates = [a, b] if b else [a]
        self.status.set("Calculating…")
        self.w.update_idletasks()
        try:
            data = []
            for i, dt in enumerate(dates):
                f = self.groups[self.name(i)][dt]
                rec = parse(f, self.cfg.get("mapping"))
                if rec[1] != dt or (rec[0] and not self.name(i).endswith(rec[0])):
                    raise ValueError("File changed. Refresh folder.")
                data.append(rec[-1])
            self.fig.clear()
            results = []
            self.labels = []
            for i, (dt, rows) in enumerate(zip(dates, data)):
                mode = "Surface" if i in self.custom else self.parcel.get()
                diag, trace = diagnose(rows, mode, self.custom.get(i, 0))
                results.append(diag)
                title = f"{'AB'[i]}   {self.name(i)}   /   {dt.date()}  {utc_clock(dt)}"

                if i in self.custom:
                    title += f"   ·   {rows[self.custom[i]][0]:g} hPa"
                else:
                    title += "   ·   " + mode
                self.labels.append(title)
                ax, pts = panel(
                    self.fig,
                    len(data),
                    i,
                    title,
                    rows,
                    trace,
                    self.kind.get(),
                    data[1 - i] if b and self.cfg.get("ghost") else None,
                    self.cfg.get("barbs", True),
                    self.cfg.get("hodo"),
                )
                self.axes[ax] = (i, rows, pts)
            self.fig.subplots_adjust(
                left=0.075, right=0.965, bottom=0.12, top=0.865, wspace=0.22
            )
            self.fig.text(
                0.5,
                0.965,
                "Temperature  •  black      Dewpoint  •  red      Parcel  •  blue      Wind  •  kt",
                ha="center",
                fontsize=9,
                color="#3b5768",
            )
            self.values = []
            for j, (k, v) in enumerate(results[0].items()):
                w = results[1][k] if b else None
                row = [
                    k,
                    fmt(v),
                    fmt(w),
                    fmt(v - w if v is not None and w is not None else None),
                ]
                self.values.append(row)
                self.table.insert(
                    "", "end", values=row, tags=("odd" if j % 2 else "even",)
                )
            self.nav.update()
            self.canvas.draw_idle()
            gap = (
                f"A − B   {(a - b).total_seconds() / 3600:+.3f} h"
                if b
                else (
                    "Single profile"
                    if self.mode.get() == "Single"
                    else "Comparison unavailable. Select another B date."
                )
            )
            self.status.set(
                f"{gap}     |     {len(self.errors)} scan issues     |     — unavailable or outside coverage     |     Drag on black trace to change parcel origin"
            )
            self.save()
        except Exception as e:
            self.empty()
            self.status.set(str(e))

    def motion(self, e):
        if e.inaxes not in self.axes:
            return
        i, rows, pts = self.axes[e.inaxes]
        dist = np.linalg.norm(e.inaxes.transData.transform(pts) - [e.x, e.y], axis=1)
        j = int(dist.argmin())
        p, t, d, z, x, y = rows[j]
        self.hover.set(
            f"{p:g} hPa   T {fmt(t)}   Td {fmt(d)} °C   {fmt(z)} m   {fmt(math.hypot(x, y) if x != None else None)} kt"
        )
        return i, j, dist[j]

    def press(self, e):
        r = self.motion(e)
        if r and r[2] < 16 and not self.nav.mode:
            self.drag = e.inaxes

    def release(self, e):
        if self.drag and self.drag == e.inaxes:
            i, j, _ = self.motion(e)
            self.custom[i] = j
            self.render()
        self.drag = None

    def export(self):
        if not self.axes:
            return
        f = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[(k, "*." + k) for k in ("png", "svg", "pdf")],
        )
        if f and Path(f).suffix.lower() in (".png", ".pdf", ".svg"):
            try:
                with open(f, "xb") as stream:
                    self.fig.savefig(stream, format=Path(f).suffix[1:].lower(), dpi=300)
            except OSError as err:
                messagebox.showerror("Choose a new file", str(err))

    def csv(self):
        if not self.axes:
            return
        f = filedialog.asksaveasfilename(defaultextension=".csv")
        if f:
            if Path(f).exists():
                return messagebox.showwarning("Export", "Choose a new filename.")
            with open(f, "x", encoding="utf-8-sig", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(
                    [
                        "Measure",
                        self.labels[0],
                        self.labels[1] if len(self.labels) > 1 else "B",
                        "A minus B",
                    ]
                )
                writer.writerows(self.values)

    def document(self, title, text):
        win = tk.Toplevel(self.w)
        win.title(title)
        box = tk.Text(win, wrap="word", padx=20, pady=16)
        box.pack(fill="both", expand=True)
        box.insert("end", text)
        box.configure(state="disabled")

    def help(self):
        win = tk.Toplevel(self.w)
        win.title("TephiPair  /  Illustrated guide")
        win.geometry("760x650")
        ttk.Button(
            win,
            text="Explore Demo Soundings",
            command=lambda: (win.destroy(), self.open(DEMO)),
        ).pack(pady=6)
        box = tk.Text(win, wrap="word", padx=18, pady=14, font=("TkDefaultFont", 11))
        scroll = ttk.Scrollbar(win, command=box.yview)
        scroll.pack(side="right", fill="y")
        box.configure(yscrollcommand=scroll.set)
        box.pack(fill="both", expand=True)
        box.tag_configure(
            "heading",
            font=("TkDefaultFont", 14, "bold"),
            foreground="#16576a",
            spacing1=10,
            spacing3=5,
        )
        box.images = []
        for line in (BASE / "GUIDE.md").read_text("utf8").splitlines():
            if line.startswith("!["):
                image = tk.PhotoImage(
                    file=str(BASE / line.split("](")[1][:-1])
                ).subsample(2)
                box.images.append(image)
                box.image_create("end", image=image)
                box.insert("end", "\n")
            else:
                box.insert(
                    "end",
                    line.lstrip("# ").replace("**", "") + "\n",
                    "heading" if line.startswith("#") else "body",
                )
        box.configure(state="disabled")

    def report(self):
        self.document(
            "Scan report",
            "\n".join(f"{k}   {v}" for k, v in getattr(self, "errors", {}).items())
            or "No issues",
        )

    def settings(self):
        win = tk.Toplevel(self.w)
        win.title("Settings")
        for k in ["barbs", "ghost", "hodo"]:
            var = tk.BooleanVar(value=self.cfg.get(k, k == "barbs"))
            ttk.Checkbutton(
                win,
                text={
                    "barbs": "Wind barbs",
                    "ghost": "Overlay paired temperature",
                    "hodo": "Hodograph",
                }[k],
                variable=var,
                command=lambda v=var, key=k: self.cfg.update({key: v.get()}),
            ).pack(anchor="w")
        ttk.Label(win, text="Folder layout").pack()
        layout = ttk.Combobox(
            win, values=["Auto", "Single folder", "Subfolders"], state="readonly"
        )
        layout.set(self.cfg.get("layout", "Auto"))
        layout.pack()
        ttk.Label(win, text="Recent folders").pack()
        for path in self.cfg.get("recent", []):
            ttk.Button(
                win,
                text=Path(path).name,
                command=lambda f=path: (win.destroy(), self.open(Path(f))),
            ).pack(fill="x")

        def clear(reset=False):
            self.cfg = (
                {}
                if reset
                else {
                    k: v
                    for k, v in self.cfg.items()
                    if k not in ["index", "recent", "station"]
                }
            )
            self.file.write_text(json.dumps(self.cfg), "utf8")
            if reset:
                self.w.destroy()
            else:
                win.destroy()

        def apply():
            self.cfg["layout"] = layout.get()
            win.destroy()
            self.save()
            self.refresh()

        for text, fn in [
            ("Apply", apply),
            ("Clear recent folders", clear),
            ("Reset and close", lambda: clear(True)),
        ]:
            ttk.Button(win, text=text, command=fn).pack(fill="x")


if __name__ == "__main__":
    root = tk.Tk()
    if "--self-test" in sys.argv:
        import tempfile

        with tempfile.TemporaryDirectory() as temp:
            app = App(root, Path(temp))
            app.open(DEMO)
            root.update()
            assert len(app.axes) == 2 and len(app.groups) == 2
            app.kind.set("Tephigram")
            app.render()
            root.update()
            assert len(app.axes) == 2
            app.fig.savefig(Path(temp) / "test.png")
            root.destroy()
    else:
        app = App(root)
        root.mainloop()
