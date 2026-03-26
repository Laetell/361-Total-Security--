import os
import subprocess
import json
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk 
import time
from datetime import datetime

class Scanner2000:
    def __init__(self, root):
        self.root = root
        self.root.title("🛡️ 361 Total Security - Professional Security Suite")
        self.root.geometry("1150x850")
        self.root.configure(bg="#111827") 

        self.report = {}
        self.counts = {"permissions": 0, "network": 0, "packages": 0}
        self.start_time = 0
        self.is_scanning = False 

        self.canvas = tk.Canvas(self.root, width=1150, height=850, 
                               bg="#111827", highlightthickness=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.create_background_shapes()

        self.create_widgets()

    def create_background_shapes(self):
        color = "#1e293b" 
        for i in range(0, 1200, 100):
            self.canvas.create_line(0, i, 1200, i, fill=color, width=1)
            self.canvas.create_line(i, 0, i, 900, fill=color, width=1)

    def create_widgets(self):
        header = tk.Label(self.root, text="🚀361 Total Security",
                         font=("Arial Black", 26, "bold"), bg="#111827", fg="#38bdf8", pady=20)
        header.pack()

        btn_frame = tk.Frame(self.root, bg="#111827")
        btn_frame.pack(pady=10)

        self.btn_run = tk.Button(btn_frame, text="ЗАПУСТИТЬ АНАЛИЗ СИСТЕМЫ", 
                                 font=("Verdana", 11, "bold"), bg="#ef4444", fg="white", 
                                 padx=25, pady=10, bd=0, cursor="hand2", command=self.run_scan)
        self.btn_run.grid(row=0, column=0, padx=10)

        self.btn_txt = tk.Button(btn_frame, text="СГЕНЕРИРОВАТЬ ОТЧЕТ (.TXT)", 
                                 font=("Verdana", 11, "bold"), bg="#1f2937", fg="#10b981", 
                                 padx=25, pady=10, bd=0, cursor="hand2", command=self.save_text_report)
        self.btn_txt.grid(row=0, column=1, padx=10)
        self.btn_txt.config(state=tk.DISABLED)

        self.timer_label = tk.Label(self.root, text="ВРЕМЯ АНАЛИЗА: 0.0 сек", 
                                   font=("Consolas", 11, "bold"), bg="#111827", fg="#94a3b8")
        self.timer_label.pack()

        style = ttk.Style()
        style.theme_use('default')
        style.configure("TNotebook", background="#111827", borderwidth=0)
        style.configure("TNotebook.Tab", background="#1f2937", foreground="white", padding=(15, 5))
        style.map("TNotebook.Tab", background=[("selected", "#38bdf8")], foreground=[("selected", "#111827")])

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(padx=30, pady=15, fill="both", expand=True)

        self.tab_log = tk.Frame(self.notebook, bg="#030712")
        self.notebook.add(self.tab_log, text=" 🖥️ КОНСОЛЬ ПОИСКА ")
        
        self.log_area = scrolledtext.ScrolledText(self.tab_log, font=("Consolas", 10), 
                                                 bg="#030712", fg="#10b981", borderwidth=0, 
                                                 padx=15, pady=15, insertbackground="white")
        self.log_area.pack(fill="both", expand=True)
        self.log_area.insert(tk.END, ">>> Система готова к защите. Ожидание запуска...\n")

        self.tab_stats = tk.Frame(self.notebook, bg="#030712")
        self.notebook.add(self.tab_stats, text=" 📊 ТАБЛИЦА РЕКОМЕНДАЦИЙ ")
        
        self.stats_area = scrolledtext.ScrolledText(self.tab_stats, font=("Consolas", 10), 
                                                   bg="#030712", fg="#38bdf8", borderwidth=0, 
                                                   padx=15, pady=15)
        self.stats_area.pack(fill="both", expand=True)
        self.stats_area.insert(tk.END, ">>> Ожидание результатов анализа...\n")
        self.stats_area.config(state=tk.DISABLED)

        self.status = tk.Label(self.root, text=" СТАТУС: ГОТОВ", bd=0, 
                              anchor=tk.W, bg="#1f2937", fg="#f3f4f6", 
                              font=("Verdana", 9), padx=10, pady=6)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

    def log(self, message):
        self.log_area.insert(tk.END, str(message) + "\n")
        self.log_area.see(tk.END)
        self.root.update()

    def update_timer(self):
        if self.is_scanning:
            elapsed = round(time.time() - self.start_time, 1)
            self.timer_label.config(text=f"ВРЕМЯ АНАЛИЗА: {elapsed} сек")
            self.root.after(100, self.update_timer)

    def save_text_report(self):
        if not self.report: return
        now_str = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"audit_report_{now_str}.txt"
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("=== ОТЧЕТ БЕЗОПАСНОСТИ 361 Total Security ===\n")
                f.write(f"Дата: {self.report['SCAN_METADATA']['ДАТА']} {self.report['SCAN_METADATA']['ВРЕМЯ']}\n")
                for _, items in self.report["AUDIT_RESULTS"].items():
                    for r in items:
                        f.write(f"Объект: {r.get('ОБЪЕКТ')}\n")
                        f.write(f"Угроза: {r.get('ОШИБКА')}\n")
                        f.write(f"Рекомендация: {r.get('РЕКОМЕНДАЦИЯ')}\n\n")
            messagebox.showinfo("Успех", f"Отчет сохранен:\n{filename}")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def run_scan(self):
        self.btn_run.config(state=tk.DISABLED, text="🚧 ПОИСК...")
        self.btn_txt.config(state=tk.DISABLED)
        self.log_area.delete(1.0, tk.END)
        self.notebook.select(0)
        
        self.is_scanning = True
        self.start_time = time.time()
        self.update_timer()
        self.counts = {"permissions": 0, "network": 0, "packages": 0}
        
        try: kernel = os.uname().release
        except: kernel = "N/A"

        self.report = {
            "SCAN_METADATA": {"ДАТА": datetime.now().strftime("%d.%m.%Y"), "ВРЕМЯ": datetime.now().strftime("%H:%M:%S"), "ВЕРСИЯ": kernel},
            "AUDIT_RESULTS": {"FILES": [], "NETWORK": [], "PACKAGES": []}
        }
        
        self.log("[*] ИНИЦИАЛИЗАЦИЯ 361 Total Security...")
        self.audit_permissions()
        self.audit_network()
        self.audit_packages()
        
        self.is_scanning = False
        final_time = round(time.time() - self.start_time, 2)
        self.show_summary_in_gui(final_time)
        
        self.btn_run.config(state=tk.NORMAL, text="ЗАПУСТИТЬ АНАЛИЗ СИСТЕМЫ")
        self.btn_txt.config(state=tk.NORMAL)
        self.notebook.select(1)

    def audit_permissions(self):
        self.log("[>>>] Анализ системных путей...")
        target_dirs = ['/etc', '/var', '/home']
        secret_patterns = ('.key', '.pem', 'shadow', 'password', '.env')
        for base_path in target_dirs:
            if not os.path.exists(base_path): continue
            for root, _, files in os.walk(base_path):
                for name in files:
                    full_path = os.path.join(root, name)
                    try:
                        mode = oct(os.stat(full_path).st_mode)[-3:]
                        issue = None
                        if mode in ('777', '666'): issue = "Опасные права доступа"
                        elif any(p in name.lower() for p in secret_patterns) and int(mode[-1]) >= 4: issue = "Секретные данные открыты"
                        if issue:
                            self.log(f" [!] {issue}: {full_path} ({mode})")
                            self.report["AUDIT_RESULTS"]["FILES"].append({
                                "ОБЪЕКТ": full_path, "ОШИБКА": issue, "РЕКОМЕНДАЦИЯ": f"sudo chmod 600 {full_path}"
                            })
                            self.counts["permissions"] += 1
                    except: continue

    def audit_network(self):
        self.log("\n[>>>] Сетевой аудит...")
        ports = {21: "FTP", 23: "Telnet", 80: "HTTP"}
        try:
            output = subprocess.check_output(["ss", "-tulpn"]).decode()
            for p, name in ports.items():
                if (":" + str(p) + " ") in output:
                    self.log(f" [!] Обнаружен опасный порт {p} ({name})")
                    self.report["AUDIT_RESULTS"]["NETWORK"].append({
                        "ОБЪЕКТ": f"Порт {p} ({name})", "ОШИБКА": "Незащищенный протокол", "РЕКОМЕНДАЦИЯ": f"sudo ufw deny {p}"
                    })
                    self.counts["network"] += 1
        except: pass

    def audit_packages(self):
        self.log("\n[>>>] Проверка пакетов...")
        vdb = {"nginx": "1.18", "openssh-server": "8.2", "apache2": "2.4"}
        try:
            cmd = ["dpkg-query", "-W", "--showformat=${Package} ${Version}\n"]
            pkgs = subprocess.check_output(cmd).decode().split('\n')
            for line in pkgs:
                parts = line.split()
                if len(parts) >= 2:
                    p_name, p_ver = parts[0], parts[1]
                    if p_name in vdb and vdb[p_name] in p_ver:
                        self.log(f" [!] Уязвимый пакет: {p_name} v{p_ver}")
                        self.report["AUDIT_RESULTS"]["PACKAGES"].append({
                            "ОБЪЕКТ": p_name, "ОШИБКА": "Уязвимая версия ПО", "РЕКОМЕНДАЦИЯ": f"sudo apt upgrade {p_name}"
                        })
                        self.counts["packages"] += 1
        except: pass

    def show_summary_in_gui(self, final_time):
        total = sum(self.counts.values())
        self.report["SCAN_METADATA"]["ВРЕМЯ ПРОВЕРКИ"] = f"{final_time}s"
        with open('audit_report.json', 'w', encoding='utf-8') as f:
            json.dump(self.report, f, indent=4, ensure_ascii=False)

        # Вывод в ПЕРВУЮ вкладку (Консоль)
        self.log("\n" + "="*65)
        self.log(f"🏁 АНАЛИЗ ЗАВЕРШЕН ЗА {final_time} СЕКУНД")
        self.log(f" [1] Файловые угрозы:      {self.counts['permissions']}")
        self.log(f" [2] Сетевые уязвимости:   {self.counts['network']}")
        self.log(f" [3] Устаревшие пакеты:    {self.counts['packages']}")
        self.log(f"[*] СУММАРНОЕ ЧИСЛО УГРОЗ: {total}")
        self.log(f" [ИНФО] Полный JSON-отчет: audit_report.json")
        self.log("="*65)

        # Вывод во ВТОРУЮ вкладку (Таблица)
        self.stats_area.config(state=tk.NORMAL)
        self.stats_area.delete(1.0, tk.END)
        self.stats_area.insert(tk.END, f"📋 ТАБЛИЦА РЕКОМЕНДАЦИЙ (Найдено: {total})\n\n")
        
        sep = " " + "═"*43 + "╤" + "═"*28 + "╤" + "═"*33 + "\n"
        head = f" │ {'ОБЪЕКТ УГРОЗЫ':<41} │ {'ОПИСАНИЕ':<26} │ {'РЕКОМЕНДАЦИЯ':<31} │\n"
        mid = " " + "─"*43 + "┼" + "─"*28 + "┼" + "─"*33 + "\n"
        bottom = " " + "═"*43 + "╧" + "═"*28 + "╧" + "═"*33 + "\n"

        self.stats_area.insert(tk.END, sep + head + mid)

        for _, items in self.report["AUDIT_RESULTS"].items():
            for item in items:
                obj = str(item['ОБЪЕКТ'])
                if len(obj) > 41: obj = "..." + obj[-38:]
                err = str(item['ОШИБКА'])[:26]
                fix = str(item['РЕКОМЕНДАЦИЯ'])[:31]
                self.stats_area.insert(tk.END, f" │ {obj:<41} │ {err:<26} │ {fix:<31} │\n")

        self.stats_area.insert(tk.END, bottom)
        self.stats_area.config(state=tk.DISABLED)
        
        self.status.config(text=f" СТАТУС: ГОТОВО ({total} УГРОЗ)")
        messagebox.showinfo("361 Total Security", f"Готово! Найдено угроз: {total}")

if __name__ == "__main__":
    root = tk.Tk()
    app = Scanner2000(root)
    root.mainloop()
