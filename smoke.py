# Copyright 2026 Saif Obaid Saif AlDarmaki
# SPDX-License-Identifier: Apache-2.0
from app import App, Path, tk, DEMO, sys, filedialog
from datetime import timedelta
import tempfile
from PIL import ImageGrab
from unittest.mock import patch

with tempfile.TemporaryDirectory() as tmp:
    w = tk.Tk()
    home = Path(tmp)
    a = App(w, home)
    w.geometry("1250x840+0+0")
    a.open(DEMO)
    w.update()
    assert len(a.axes) == 2, a.status.get()
    assert "A − B" in a.status.get()

    def capture(name):
        if "--capture" not in sys.argv:
            return
        w.lift()
        w.update()
        import time

        time.sleep(0.6)
        x, y = w.winfo_rootx(), w.winfo_rooty()
        ImageGrab.grab(
            (x, y, x + w.winfo_width(), y + w.winfo_height()), all_screens=True
        ).save(name)

    capture("workstation.png")
    assert a.time[0].get() == "12:00Z" and a.time[1].get() == "00:00Z"
    a.help()
    w.update()
    guide = next(c for c in w.winfo_children() if isinstance(c, tk.Toplevel))
    assert any(len(getattr(child, "images", [])) == 3 for child in guide.winfo_children())
    guide.destroy()
    a.mode.set("Same cycle")
    a.latest()
    capture("same-cycle.png")
    a.swap()
    assert a.selected(1) - a.selected(0) == timedelta(days=1)
    a.station.current(1)
    a.mode.set("Cross station")
    a.latest()
    assert a.name(0) != a.name(1)
    a.kind.set("Tephigram")
    a.render()
    capture("contrast.png")
    w.geometry("1000x700")
    w.update()
    assert len(a.axes) == 2, a.status.get()
    from matplotlib.backend_bases import MouseEvent

    ax = next(iter(a.axes))
    for fun, j in [(a.press, 0), (a.release, 3)]:
        fun(
            MouseEvent(
                "button_press_event",
                a.canvas,
                *ax.transData.transform(a.axes[ax][2][j]),
            )
        )
    assert a.custom[0] == 3
    for ext in ["png", "svg", "pdf", "csv"]:
        f = home / ("export." + ext)
        with patch.object(filedialog, "asksaveasfilename", return_value=str(f)):
            (a.csv if ext == "csv" else a.export)()
        assert f.stat().st_size > 200
    w.update()
    w.destroy()
    w = tk.Tk()
    b = App(w, home)
    assert b.kind.get() == "Tephigram" and len(b.axes) == 2
    b.open(DEMO / "Synthetic Bravo")
    assert len(b.axes) == 1
    b.open(home / "missing")
    assert not b.axes
    w.update()
    w.destroy()
    print("GUI smoke passed")
