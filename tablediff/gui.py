# SPDX-License-Identifier: GPL-3.0-or-later
# Steuert die Tk-Oberfläche von der Dateiauswahl bis zum fertigen Report.
# Start: load_tkinter_gui_modules, run_gui.
# Systemdarstellung: prefers_dark_mode mit der lokalen Struktur HighContrast.
# Methoden von TableDiffGui:
#   Fenster: __init__, _configure_style, _build, _fit_window_to_content.
#   Dateidialoge: _select_input, _select_parameters, _select_output.
#   Vergleich und Browseraufruf: _run_compare.

from __future__ import annotations

import os
import re
import subprocess
import sys
import webbrowser
from pathlib import Path
from typing import TYPE_CHECKING

from .metadata import APP_NAME, APP_VERSION, DEFAULT_TABLE_MARKER
from .report import build_report

if TYPE_CHECKING:
    import tkinter as tk


def load_tkinter_gui_modules() -> None:
    global tk, filedialog, font, messagebox, ttk

    if "tk" in globals():
        return

    import tkinter as tk
    from tkinter import filedialog, font, messagebox, ttk


def prefers_dark_mode() -> bool:
    if sys.platform == "win32":
        import ctypes
        import winreg
        from ctypes import wintypes

        class HighContrast(ctypes.Structure):
            _fields_ = [
                ("size", wintypes.UINT),
                ("flags", wintypes.DWORD),
                ("scheme", ctypes.c_void_p),
            ]

        contrast = HighContrast()
        contrast.size = ctypes.sizeof(contrast)
        spi_get_high_contrast = 0x0042
        high_contrast_on = 0x0001
        if not ctypes.windll.user32.SystemParametersInfoW(
            spi_get_high_contrast, contrast.size, ctypes.byref(contrast), 0
        ) or contrast.flags & high_contrast_on:
            return False

        try:
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
            ) as key:
                return winreg.QueryValueEx(key, "AppsUseLightTheme")[0] == 0
        except OSError:
            return False

    if not sys.platform.startswith("linux"):
        return False

    # A frozen build must use the system libraries for desktop utilities.
    env = os.environ.copy()
    if getattr(sys, "frozen", False):
        original_path = env.pop("LD_LIBRARY_PATH_ORIG", None)
        if original_path is None:
            env.pop("LD_LIBRARY_PATH", None)
        else:
            env["LD_LIBRARY_PATH"] = original_path

    commands = [
        (
            "gdbus", "call", "--session", "--dest", "org.freedesktop.portal.Desktop",
            "--object-path", "/org/freedesktop/portal/desktop",
            "--method", "org.freedesktop.portal.Settings.ReadOne",
            "org.freedesktop.appearance", "color-scheme",
        ),
        ("gsettings", "get", "org.gnome.desktop.interface", "color-scheme"),
    ]
    for command in commands:
        try:
            result = subprocess.run(
                command, capture_output=True, text=True, timeout=1, env=env, check=True
            )
        except (OSError, subprocess.SubprocessError):
            continue
        if command[0] == "gdbus":
            scheme = re.search(r"\buint32 ([12])\b", result.stdout)
            if scheme:
                return scheme[1] == "1"
        else:
            return result.stdout.strip() == "'prefer-dark'"
    return False


class TableDiffGui:
    GUI_MIN_WIDTH = 780
    GUI_PREFERRED_WIDTH = 900
    GUI_SCREEN_MARGIN_X = 80
    GUI_SCREEN_MARGIN_Y = 120
    GUI_CONTENT_PADDING_Y = 32

    def __init__(self, root: tk.Tk) -> None:
        load_tkinter_gui_modules()
        self.root = root
        self.root.title(f"{APP_NAME} {APP_VERSION}")
        self.file_vars = [tk.StringVar() for _ in range(4)]
        self.parameter_var = tk.StringVar()
        self.marker_var = tk.StringVar(value=DEFAULT_TABLE_MARKER)
        self.output_var = tk.StringVar(value=str(Path.cwd() / "tablediff_report.html"))
        self.open_report_var = tk.BooleanVar(value=True)
        self.status_var = tk.StringVar(value="Bitte 1 bis 4 HTML-Dateien auswählen.")
        self._configure_style()
        self._build()
        self._fit_window_to_content()

    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        if prefers_dark_mode() and "clam" in style.theme_names():
            style.theme_use("clam")
            style.configure(
                ".",
                background="#292c30",
                foreground="#f2f3f4",
                bordercolor="#737981",
                lightcolor="#484d54",
                darkcolor="#202226",
                selectbackground="#94bdf5",
                selectforeground="#1a2433",
            )
            style.configure("TEntry", fieldbackground="#202226", insertcolor="#f2f3f4")
            style.map(
                "TEntry",
                fieldbackground=[("disabled", "#292c30"), ("readonly", "#292c30")],
            )
            style.map("TButton", background=[("pressed", "#515861"), ("active", "#3c4148")])
            style.configure(
                "TCheckbutton", indicatorbackground="#202226", indicatorforeground="#f2f3f4"
            )
            style.map(
                "TCheckbutton",
                background=[("active", "#3c4148")],
                indicatorbackground=[("selected", "#94bdf5"), ("!selected", "#202226")],
                indicatorforeground=[("selected", "#1a2433"), ("!selected", "#f2f3f4")],
            )
            self.root.configure(background=style.lookup("TFrame", "background"))

        default_font = font.nametofont("TkDefaultFont", root=self.root)
        title_font = (default_font.actual("family"), 16)
        section_font = (default_font.actual("family"), 11, "bold")
        style.configure("Title.TLabel", font=title_font)
        style.configure("Section.TLabel", font=section_font)
        style.configure("Panel.TFrame", relief="solid", borderwidth=1)
        style.configure("Compare.TEntry", padding=5)
        style.configure("Compare.TButton", padding=(10, 6))

    def _build(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        shellbar = ttk.Frame(self.root, padding=(20, 12))
        shellbar.grid(row=0, column=0, sticky="ew")
        ttk.Label(shellbar, text=APP_NAME, style="Section.TLabel").grid(
            row=0, column=0, sticky="w", padx=(0, 12)
        )
        ttk.Label(shellbar, text="Codeplug Vergleich").grid(row=0, column=1, sticky="w")

        page = ttk.Frame(self.root, padding=16)
        page.grid(row=1, column=0, sticky="nsew")
        page.columnconfigure(0, weight=1)
        page.rowconfigure(1, weight=1)

        header = ttk.Frame(page, padding=(18, 14), style="Panel.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="Codeplug Vergleich", style="Title.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            header,
            text="HTML-Dateien auswählen und einen UI5-ähnlichen Vergleichsreport erzeugen.",
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        panel = ttk.Frame(page, style="Panel.TFrame")
        panel.grid(row=1, column=0, sticky="nsew")
        panel.columnconfigure(0, weight=1)

        panel_header = ttk.Frame(panel, padding=(14, 10))
        panel_header.grid(row=0, column=0, sticky="ew")
        ttk.Label(
            panel_header, text="Vergleichsparameter", style="Section.TLabel"
        ).grid(row=0, column=0, sticky="w")

        frame = ttk.Frame(panel, padding=14)
        frame.grid(row=1, column=0, sticky="nsew")
        frame.columnconfigure(1, weight=1)

        ttk.Label(frame, text="HTML-Dateien").grid(
            row=0, column=0, columnspan=3, sticky="w"
        )
        for index, file_var in enumerate(self.file_vars, start=1):
            row = index
            label = "Datei 1" if index == 1 else f"Datei {index} (optional)"
            ttk.Label(frame, text=label).grid(
                row=row, column=0, sticky="w", pady=4
            )
            ttk.Entry(frame, textvariable=file_var, style="Compare.TEntry").grid(
                row=row, column=1, sticky="ew", padx=10, pady=4
            )
            ttk.Button(
                frame,
                text="Auswählen",
                style="Compare.TButton",
                command=lambda i=index - 1: self._select_input(i),
            ).grid(row=row, column=2, sticky="ew", pady=3)

        parameter_row = 5
        ttk.Label(frame, text="Parameter-CSV (optional)").grid(
            row=parameter_row, column=0, sticky="w", pady=4
        )
        ttk.Entry(frame, textvariable=self.parameter_var, style="Compare.TEntry").grid(
            row=parameter_row, column=1, sticky="ew", padx=10, pady=4
        )
        ttk.Button(
            frame,
            text="Auswählen",
            style="Compare.TButton",
            command=self._select_parameters,
        ).grid(row=parameter_row, column=2, sticky="ew", pady=3)

        marker_row = 6
        ttk.Label(frame, text="Tabellen-Suchbegriff").grid(
            row=marker_row, column=0, sticky="w", pady=(14, 4)
        )
        ttk.Entry(frame, textvariable=self.marker_var, style="Compare.TEntry").grid(
            row=marker_row,
            column=1,
            columnspan=2,
            sticky="ew",
            padx=(10, 0),
            pady=(14, 4),
        )

        output_row = 7
        ttk.Label(frame, text="Ausgabedatei").grid(
            row=output_row, column=0, sticky="w", pady=4
        )
        ttk.Entry(frame, textvariable=self.output_var, style="Compare.TEntry").grid(
            row=output_row, column=1, sticky="ew", padx=10, pady=4
        )
        ttk.Button(
            frame,
            text="Speichern unter",
            style="Compare.TButton",
            command=self._select_output,
        ).grid(row=output_row, column=2, sticky="ew", pady=4)

        ttk.Checkbutton(
            frame,
            text="Report nach dem Erzeugen öffnen",
            variable=self.open_report_var,
        ).grid(row=8, column=0, columnspan=3, sticky="w", pady=(10, 4))

        action_frame = ttk.Frame(frame)
        action_frame.grid(row=9, column=0, columnspan=3, sticky="ew", pady=(14, 4))
        action_frame.columnconfigure(0, weight=1)
        ttk.Button(
            action_frame,
            text="Vergleich starten",
            style="Compare.TButton",
            command=self._run_compare,
        ).grid(row=0, column=1)
        ttk.Button(
            action_frame, text="Beenden", style="Compare.TButton", command=self.root.destroy
        ).grid(row=0, column=2, padx=(8, 0))

        ttk.Label(page, textvariable=self.status_var).grid(
            row=2, column=0, sticky="w", pady=(10, 0)
        )

    def _fit_window_to_content(self) -> None:
        self.root.update_idletasks()

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        max_width = max(self.GUI_MIN_WIDTH, screen_width - self.GUI_SCREEN_MARGIN_X)
        max_height = max(480, screen_height - self.GUI_SCREEN_MARGIN_Y)

        requested_width = self.root.winfo_reqwidth()
        requested_height = self.root.winfo_reqheight() + self.GUI_CONTENT_PADDING_Y
        window_width = min(max(self.GUI_PREFERRED_WIDTH, requested_width), max_width)
        window_height = min(requested_height, max_height)

        min_width = min(self.GUI_MIN_WIDTH, window_width)
        min_height = min(requested_height, window_height)
        self.root.minsize(min_width, min_height)

        position_x = max(0, (screen_width - window_width) // 2)
        position_y = max(0, (screen_height - window_height) // 3)
        self.root.geometry(f"{window_width}x{window_height}+{position_x}+{position_y}")

    def _select_input(self, index: int) -> None:
        filename = filedialog.askopenfilename(
            title="HTML-Datei auswählen",
            filetypes=[("HTML-Dateien", "*.html *.htm"), ("Alle Dateien", "*.*")],
        )
        if filename:
            self.file_vars[index].set(filename)
            if index == 0:
                self.output_var.set(
                    str(Path(filename).with_name("tablediff_report.html"))
                )

    def _select_parameters(self) -> None:
        filename = filedialog.askopenfilename(
            title="Parameter-CSV auswählen",
            filetypes=[("CSV-Dateien", "*.csv"), ("Alle Dateien", "*.*")],
        )
        if filename:
            self.parameter_var.set(filename)

    def _select_output(self) -> None:
        filename = filedialog.asksaveasfilename(
            title="Vergleichsreport speichern",
            defaultextension=".html",
            initialfile=Path(self.output_var.get()).name,
            filetypes=[("HTML-Dateien", "*.html"), ("Alle Dateien", "*.*")],
        )
        if filename:
            self.output_var.set(filename)

    def _run_compare(self) -> None:
        input_files = [
            Path(file_var.get())
            for file_var in self.file_vars
            if file_var.get().strip()
        ]
        table_marker = self.marker_var.get()
        output_file = Path(self.output_var.get())

        if not 1 <= len(input_files) <= 4:
            messagebox.showerror("Fehler", "Bitte 1 bis 4 HTML-Dateien auswählen.")
            return

        if not table_marker:
            messagebox.showerror(
                "Fehler", "Der Tabellen-Suchbegriff darf nicht leer sein."
            )
            return

        missing_files = [path for path in input_files if not path.is_file()]
        if missing_files:
            messagebox.showerror(
                "Fehler",
                "Datei nicht gefunden:\n"
                + "\n".join(str(path) for path in missing_files),
            )
            return

        try:
            self.status_var.set("Vergleich wird erzeugt ...")
            self.root.update_idletasks()
            output_file.parent.mkdir(parents=True, exist_ok=True)
            parameter_path = self.parameter_var.get().strip()
            build_report(
                input_files, output_file, table_marker,
                parameter_file=Path(parameter_path) if parameter_path else None,
            )
        except Exception as error:
            self.status_var.set("Fehler beim Erzeugen des Reports.")
            messagebox.showerror("Fehler", str(error))
            return

        self.status_var.set(f"Report geschrieben: {output_file}")
        if self.open_report_var.get():
            opened = webbrowser.open(output_file.resolve().as_uri())
            if not opened:
                messagebox.showinfo(
                    "Report erzeugt", f"Report wurde erzeugt:\n{output_file}"
                )


def run_gui() -> int:
    load_tkinter_gui_modules()
    root = tk.Tk()
    TableDiffGui(root)
    root.mainloop()
    return 0
