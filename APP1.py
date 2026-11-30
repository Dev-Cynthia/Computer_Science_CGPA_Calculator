
# Tkinter Frontend for CGPA Calculator
# UPDATED: Added Age Range + Gender
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from pathlib import Path
import re
import json
from datetime import datetime
import mysql.connector
from mysql.connector import Error

# ============ MYSQL - SAVE TO DATABASE TOO ============
def save_to_mysql(name, reg_no, session, level, sem, gpa, cgpa, total_units, courses_for_mysql, age_range="", gender=""):
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
        )
        cursor = conn.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS cgpa_db")
        cursor.execute("USE cgpa_db")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS results (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100),
                reg_no VARCHAR(50),
                session VARCHAR(50),
                level VARCHAR(10),
                semester VARCHAR(10),
                gpa FLOAT,
                cgpa FLOAT,
                total_units INT,
                age_range VARCHAR(20),
                gender VARCHAR(10),
                saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # If table already exists 
        try:
            cursor.execute("ALTER TABLE results ADD COLUMN age_range VARCHAR(20)")
        except: pass
        try:
            cursor.execute("ALTER TABLE results ADD COLUMN gender VARCHAR(10)")
        except: pass
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS course_scores (
                id INT AUTO_INCREMENT PRIMARY KEY,
                reg_no VARCHAR(50),
                session VARCHAR(50),
                level VARCHAR(10),
                semester VARCHAR(10),
                course_code VARCHAR(20),
                course_title VARCHAR(100),
                score FLOAT,
                unit INT,
                grade VARCHAR(5),
                grade_point INT,
                saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute(
            "INSERT INTO results (name, reg_no, session, level, semester, gpa, cgpa, total_units, age_range, gender) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (name, reg_no, session, level, sem, round(float(gpa), 2), round(float(cgpa), 2) if cgpa is not None else None, int(total_units), age_range, gender)
        )
        for c in courses_for_mysql:
            cursor.execute(
                "INSERT INTO course_scores (reg_no, session, level, semester, course_code, course_title, score, unit, grade, grade_point) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (reg_no, session, level, sem, c['code'], c['title'], c['score'], c['unit'], c['grade'], c['point'])
            )
        conn.commit()
        conn.close()
        print("Saved to MySQL!")
    except Error as e:
        print(f"MySQL Error: {e}")

# ============ BACKEND  ============
grade_scale = {'A': 5, 'B': 4, 'C': 3, 'D': 2, 'E': 1, 'F': 0}

BASE_DIR = Path(__file__).parent
RESULTS_DIR = BASE_DIR / "student_results"
RESULTS_DIR.mkdir(exist_ok=True)

COURSES_DB = {
    "Computer Science": {
        "100": {
            "1": {
                "compulsory": {
                    "GSP101": [2, "Study skills and basic research methods"],
                    "MTH111": [3, "Elementary Mathematics I"],
                    "PHY115": [3, "General Physics I"],
                    "COS101": [3, "Introduction to Computer Science"],
                    "GSP111": [2, "Communication Skills"],
                    "COS141": [3, "Computer Hardware"],
                    "MTH121": [3, "Elementary Mathematics 2"]
                },
                "electives": {
                    "PHY191": [2, "Practical Physics"],
                    "CHM101": [2, "Principles of Inorganic Chemistry"],
                    "BIO151": [3, "General Biology I"],
                    "STA131": [2, "Inference I"]
                },
                "min_elective_units": 3
            },
            "2": {
                "compulsory": {
                    "GSP102": [2, "Basic Grammar and Varieties of Writing"],
                    "MTH122": [3, "Elementary Mathematics III"],
                    "PHY116": [2, "General Physics II"],
                    "COS102": [3, "Introduction to problem solving"],
                    "COS124": [3, "Introduction to Database System"],
                    "PHY118": [2, "General Physics III"]
                },
                "electives": {
                    "MTH132": [3, "Elementary Mechanics I"],
                    "PHY122": [3, "Fundamental of Physics II"],
                    "STA132": [2, "Inference II"],
                    "STA172": [2, "Statistical Computing"]
                },
                "min_elective_units": 3
            }
        },
        "200": {
            "1": {
                "compulsory": {
                    "COS261": [2, "Computer Programming I"],
                    "COS265": [2, "Foundations of Sequential Programs"],
                    "COS235": [2, "Compiler Construction I"],
                    "COS271": [2, "Data Communication and Networking"],
                    "COS243": [2, "Computer Architecture and Organisation"],
                    "PHY351": [2, "Electronics"],
                    "GSP201": [2, "The Social Sciences"],
                    "GSP207": [2, "Logic, Philosophy and Human Existence"]
                },
                "electives": {
                    "MTH211": [3, "Sets, Logic and Algebra"],
                    "MTH215": [2, "Linear Algebra I"],
                    "STA205": [2, "Statistics for Physical Science and Engineering II"]
                },
                "min_elective_units": 3
            },
            "2": {
                "compulsory": {
                    "COS232": [2, "Data Structures"],
                    "COS264": [2, "Computer Programming II"],
                    "COS236": [2, "Software Engineering I"],
                    "COS234": [2, "Operating System I"],
                    "MTH242": [3, "Mathematical Methods"],
                    "GSP202": [2, "Issues in Peace and Conflict Studies"],
                    "GSP208": [2, "Nigerian Peoples and Culture"]
                },
                "electives": {
                    "MTH216": [2, "Linear Algebra II"],
                    "MYH222": [3, "Elementary Differential Equations I"],
                    "PHY242": [3, "Waves"],
                    "STA206": [2, "Statistics for Physical Sciences and Engineering II"]
                },
                "min_elective_units": 3
            }
        },
        "300": {
            "1": {
                "compulsory": {
                    "COS361": [3, "Object Oriented Programming"],
                    "COS311": [2, "Switching Algebra and Discrete Structures"],
                    "COS331": [2, "Operating Systems II"],
                    "COS333": [2, "Software Engineering II"],
                    "COS335": [2, "Artificial Intelligence I"],
                    "COS341": [2, "Computer Architecture and Organisation II"],
                    "COS337": [2, "System Analysis and Design"],
                    "CED341": [2, "Introduction to Entrepreneurship"]
                },
                "electives": {
                    "COS339": [3, "Theory of Computing"],
                    "COS313": [3, "Operation Research"],
                    "COS315": [3, "Statistical Computing"],
                    "COS317": [3, "Numerical Analysis"],
                    "COS343": [2, "Digital System Design"]
                },
                "min_elective_units": 2
            },
            "2": {
                "compulsory": {
                    "COS382": [6, "Student Industrial Work Experience Scheme"],
                    "COS384": [5, "Technical SIWES Report"],
                    "COS386": [4, "SIWES Seminar"]
                },
                "electives": {},
                "min_elective_units": 0
            }
        },
        "400": {
            "1": {
                "compulsory": {
                    "COS411": [2, "Computational Science and Numerical Methods"],
                    "COS461": [2, "Organization of Programming Languages"],
                    "COS421": [3, "Database Design and Management"],
                    "COS431": [3, "Algorithms and Complexity Analysis"],
                    "COS433": [2, "Survey of Programming Languages"],
                    "COS441": [2, "Net-centric Computing"],
                    "COS463": [3, "Structured Programming"]
                },
                "electives": {
                    "COS435": [2, "Computer Graphics and Visualization"],
                    "COS413": [3, "Computer Systems Performance Evaluation"],
                    "COS415": [3, "Modeling and Simulation"],
                    "COS437": [2, "Project Management"],
                    "COS439": [2, "Game Programming"],
                    "COS471": [2, "Web Application Development"],
                    "COS432": [3, "Formal Method of Computation"],
                    "COS417": [3, "Optimisation techniques"],
                    "COS451": [3, "Laboratory for Digital System Design"]
                },
                "min_elective_units": 2
            },
            "2": {
                "compulsory": {
                    "COS412": [2, "Formal Methods and Software Development"],
                    "COS432": [3, "Human Computer Interface"],
                    "COS438": [2, "Artificial Intelligence II"],
                    "CED342": [2, "Business Development and Management"],
                    "COS490": [6, "Final Year Project"]
                },
                "electives": {
                    "COS472": [3, "Distributed Computer System"],
                    "COS404": [3, "Special Topics in Computer Science"],
                    "COS478": [2, "Information Technology Law"],
                    "COS436": [2, "Special Topics in Software Engineering"],
                    "COS414": [3, "Queuing System Performance Evaluation"],
                    "COS434": [3, "Compiler Construction II"],
                    "COS452": [3, "Advanced Digital Laboratory"]
                },
                "min_elective_units": 3
            }
        }
    }
}

def validate_reg_no(reg_no):
    return re.match(r"^\d{4}/\d{6}$", reg_no) is not None

def validate_session(session):
    if not re.match(r"^\d{4}/\d{4}$", session):
        return False
    y1, y2 = map(int, session.split("/"))
    return y2 == y1 + 1

def get_grade_from_score(score):
    if score >= 70: return 'A'
    elif score >= 60: return 'B'
    elif score >= 50: return 'C'
    elif score >= 45: return 'D'
    elif score >= 40: return 'E'
    else: return 'F'

def get_class(cgpa):
    if cgpa >= 4.5: return "First Class"
    elif cgpa >= 3.5: return "Second Class Upper (2:1)"
    elif cgpa >= 2.40: return "Second Class Lower (2:2)"
    elif cgpa >= 1.50: return "Third Class"
    else: return "Pass - See your advisor"

def get_student_file(reg_no):
    return RESULTS_DIR / f"{reg_no.replace('/', '_')}.txt"
def get_failed_file(reg_no):
    return RESULTS_DIR / f"{reg_no.replace('/', '_')}_failed.json"
def load_failed_courses(reg_no):
    f = get_failed_file(reg_no)
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
def save_failed_courses(reg_no, d):
    get_failed_file(reg_no).write_text(json.dumps(d, indent=2), encoding="utf-8")

def get_carry_over(reg_no, level, semester):
    failed = load_failed_courses(reg_no)
    carry = {}
    levels = ["100","200","300","400"]
    idx = levels.index(level) if level in levels else 0
    for i in range(idx):
        low = levels[i]
        if low in failed and semester in failed[low]:
            for code, det in failed[low][semester].items():
                if code not in COURSES_DB["Computer Science"][level][semester]["compulsory"]:
                    carry[code] = det
    return carry

# ============ TKINTER APP ============
class CGPAApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Computer Science - CGPA Calculator")
        self.root.geometry("750x730")
        self.root.configure(bg="#f0f0f0")
        self.score_entries = {}
        self.elective_vars = {}
        self.current_courses = {}
        self.carry_over = {}
        self.total_qp_all = 0
        self.total_units_all = 0
        top = tk.Frame(root, bg="#1a5276", padx=10, pady=10)
        top.pack(fill="x")
        tk.Label(top, text="CGPA CALCULATOR - Computer Science", font=("Arial", 14, "bold"), bg="#1a5276", fg="white").pack()
        tk.Label(top, text="Enter details, select electives, enter scores, then Calculate GPA", bg="#1a5276", fg="white").pack()
        form = tk.Frame(root, bg="#f0f0f0", padx=10, pady=10)
        form.pack(fill="x")
        tk.Label(form, text="Name:", bg="#f0f0f0").grid(row=0, column=0, sticky="w")
        self.name_entry = tk.Entry(form, width=30)
        self.name_entry.grid(row=0, column=1, padx=5, pady=3)
        tk.Label(form, text="Reg No (2021/123456):", bg="#f0f0f0").grid(row=0, column=2, sticky="w")
        self.reg_entry = tk.Entry(form, width=20)
        self.reg_entry.grid(row=0, column=3, padx=5, pady=3)
        tk.Label(form, text="Session (2023/2024):", bg="#f0f0f0").grid(row=1, column=0, sticky="w")
        self.session_entry = tk.Entry(form, width=30)
        self.session_entry.insert(0, "2024/2025")
        self.session_entry.grid(row=1, column=1, padx=5, pady=3)
        tk.Label(form, text="Level:", bg="#f0f0f0").grid(row=1, column=2, sticky="w")
        self.level_var = tk.StringVar(value="200")
        ttk.Combobox(form, textvariable=self.level_var, values=["100","200","300","400"], width=17, state="readonly").grid(row=1, column=3, padx=5, pady=3)
        tk.Label(form, text="Semester:", bg="#f0f0f0").grid(row=2, column=0, sticky="w")
        self.sem_var = tk.StringVar(value="1")
        ttk.Combobox(form, textvariable=self.sem_var, values=["1","2"], width=27, state="readonly").grid(row=2, column=1, padx=5, pady=3)
        tk.Button(form, text="Load Courses", bg="#2e86c1", fg="white", command=self.load_courses).grid(row=2, column=2, columnspan=2, sticky="ew", padx=5, pady=5)
        # --- NEW: Age Range and Gender ---
        tk.Label(form, text="Age Range:", bg="#f0f0f0").grid(row=3, column=0, sticky="w")
        self.age_var = tk.StringVar(value="20-22")
        ttk.Combobox(form, textvariable=self.age_var, values=["14-16","17-19","20-22","23-26","27 and above"], width=27, state="readonly").grid(row=3, column=1, padx=5, pady=3)
        tk.Label(form, text="Gender:", bg="#f0f0f0").grid(row=3, column=2, sticky="w")
        self.gender_var = tk.StringVar(value="Male")
        ttk.Combobox(form, textvariable=self.gender_var, values=["Male","Female"], width=17, state="readonly").grid(row=3, column=3, padx=5, pady=3)
        self.canvas_frame = tk.Frame(root)
        self.canvas_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.canvas = tk.Canvas(self.canvas_frame)
        scrollbar = ttk.Scrollbar(self.canvas_frame, orient="vertical", command=self.canvas.yview)
        self.courses_frame = tk.Frame(self.canvas)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.canvas.create_window((0,0), window=self.courses_frame, anchor="nw")
        self.courses_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        tk.Label(root, text="Tick electives you did, then enter score 0-100 for each course", bg="#f0f0f0", font=("Arial", 9, "italic")).pack()
        btn_frame = tk.Frame(root, bg="#f0f0f0", pady=5)
        btn_frame.pack(fill="x", padx=10)
        tk.Button(btn_frame, text="Calculate GPA (This Semester)", bg="#27ae60", fg="white", font=("Arial", 10, "bold"), command=self.calculate_gpa).pack(side="left", padx=5, expand=True, fill="x")
        tk.Button(btn_frame, text="Add to CGPA Total", bg="#f39c12", fg="white", font=("Arial", 10, "bold"), command=self.add_to_cgpa).pack(side="left", padx=5, expand=True, fill="x")
        tk.Button(btn_frame, text="View My Results", bg="#1a5276", fg="white", command=self.view_results).pack(side="left", padx=5, expand=True, fill="x")
        self.result_text = scrolledtext.ScrolledText(root, height=10, font=("Consolas", 10))
        self.result_text.pack(fill="x", padx=10, pady=5)
        self.result_text.insert("1.0", "Results will appear here...\n1. Fill Name, Reg No, Session\n2. Choose Level & Semester -> Load Courses\n3. Tick electives -> Enter scores -> Calculate GPA\n")

    def load_courses(self):
        for w in self.courses_frame.winfo_children():
            w.destroy()
        self.score_entries.clear()
        self.elective_vars.clear()
        self.current_courses.clear()
        level = self.level_var.get()
        sem = self.sem_var.get()
        reg_no = self.reg_entry.get().strip()
        if reg_no and not validate_reg_no(reg_no):
            messagebox.showerror("Invalid Reg No", "Use format 2021/123456")
            return
        sem_data = COURSES_DB["Computer Science"][level][sem]
        compulsory = sem_data["compulsory"].copy()
        self.carry_over = get_carry_over(reg_no, level, sem) if reg_no else {}
        compulsory.update(self.carry_over)
        tk.Label(self.courses_frame, text=f"--- {level} Level | Semester {sem} | Compulsory ---", font=("Arial", 10, "bold")).pack(anchor="w", pady=5)
        for code, det in compulsory.items():
            self.add_course_row(code, det, is_elective=False, is_carry=code in self.carry_over)
        electives = sem_data["electives"]
        min_units = sem_data["min_elective_units"]
        if electives:
            tk.Label(self.courses_frame, text=f"--- Electives (Must select at least {min_units} units - tick to include) ---", font=("Arial", 10, "bold")).pack(anchor="w", pady=8)
            for code, det in electives.items():
                self.add_course_row(code, det, is_elective=True, is_carry=False)
        else:
            tk.Label(self.courses_frame, text="No electives for this semester.").pack(anchor="w")
        if self.carry_over:
            messagebox.showinfo("Carry-Over Detected", f"{len(self.carry_over)} failed course(s) added: {', '.join(self.carry_over.keys())}")

    def add_course_row(self, code, det, is_elective, is_carry):
        unit, title = det[0], det[1]
        row = tk.Frame(self.courses_frame)
        row.pack(fill="x", pady=2)
        if is_elective:
            var = tk.BooleanVar(value=False)
            self.elective_vars[code] = var
            tk.Checkbutton(row, variable=var, text=f"{code} - {title} ({unit} units)").pack(side="left")
        else:
            label = f"{code} - {title} ({unit} units)"
            if is_carry:
                label += "  *** CARRY-OVER ***"
            tk.Label(row, text=label, fg="red" if is_carry else "black").pack(side="left")
            self.current_courses[code] = det
        tk.Label(row, text="Score:").pack(side="right", padx=2)
        entry = tk.Entry(row, width=6)
        entry.pack(side="right")
        self.score_entries[code] = entry
        if is_elective:
            if not hasattr(self, 'elective_details'):
                self.elective_details = {}
            self.elective_details[code] = det

    def get_selected_courses(self):
        courses = dict(self.current_courses)
        for code, var in self.elective_vars.items():
            if var.get():
                courses[code] = self.elective_details[code]
        return courses

    def calculate_gpa(self):
        name = self.name_entry.get().strip()
        reg_no = self.reg_entry.get().strip()
        session = self.session_entry.get().strip()
        level = self.level_var.get()
        sem = self.sem_var.get()
        age_range = self.age_var.get()
        gender = self.gender_var.get()
        if not name or not validate_reg_no(reg_no):
            messagebox.showerror("Error", "Enter Name and valid Reg No (2021/123456)")
            return
        if not validate_session(session):
            messagebox.showerror("Error", "Session must be like 2023/2024 where second year = first + 1")
            return
        courses = self.get_selected_courses()
        if not courses:
            messagebox.showerror("Error", "No courses selected. Click Load Courses first.")
            return
        sem_data = COURSES_DB["Computer Science"][level][sem]
        min_units = sem_data["min_elective_units"]
        elective_units = sum(self.elective_details[c][0] for c in self.elective_vars if self.elective_vars[c].get())
        if elective_units < min_units:
            messagebox.showerror("Error", f"Select at least {min_units} elective units. You selected {elective_units}.")
            return
        total_qp = 0
        total_units = 0
        failed = {}
        lines = []
        courses_for_mysql = []
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for code, det in courses.items():
            unit, title = det[0], det[1]
            score_str = self.score_entries[code].get().strip()
            try:
                score = int(score_str)
                if not 0 <= score <= 100: raise ValueError
            except:
                messagebox.showerror("Invalid Score", f"Enter score 0-100 for {code}")
                return
            grade = get_grade_from_score(score)
            qp = grade_scale[grade] * unit
            total_qp += qp
            total_units += unit
            is_carry = code in self.carry_over
            lines.append(f"{code:<10} {title:<40} {unit:<5} {score:<7} {grade:<6} {qp}{' CARRY' if is_carry else ''}")
            courses_for_mysql.append({'code': code, 'title': title, 'unit': int(unit), 'score': float(score), 'grade': grade, 'point': grade_scale[grade]})
            if grade == 'F':
                failed[code] = det
        gpa = total_qp / total_units if total_units else 0
        self.last_gpa_data = (total_qp, total_units, gpa, lines, failed, now, courses_for_mysql, level, sem, age_range, gender)
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, f"========== {level}L | Sem {sem} | {session} ==========\n")
        self.result_text.insert(tk.END, f"Age: {age_range} | Gender: {gender}\n")
        self.result_text.insert(tk.END, f"{'Course':<10} {'Title':<40} {'Unit':<5} {'Score':<7} {'Grade':<6} Q.Point\n")
        for l in lines:
            self.result_text.insert(tk.END, l + "\n")
        self.result_text.insert(tk.END, f"\nTotal Units: {total_units} | Total QP: {total_qp} | GPA: {round(gpa,2)}\n")
        if failed:
            self.result_text.insert(tk.END, f"*** Failed {len(failed)} course(s): {', '.join(failed.keys())} - will carry over ***\n")
        student_file = get_student_file(reg_no)
        with open(student_file, "a", encoding="utf-8") as f:
            f.write(f"\n{'='*65}\nStudent: {name}\nReg No: {reg_no}\nSession: {session}\nAge Range: {age_range}\nGender: {gender}\nDate: {now}\nGPA CALCULATION\n{'='*65}\n")
            f.write(f"\n========== Computer Science | {level} Level | Semester {sem} | Session: {session} | Date: {now} ==========\n")
            f.write(f"{'Course':<10} {'Course Title':<40} {'Unit':<5} {'Score':<7} {'Grade':<6} {'Q.Point'}\n")
            for l in lines:
                f.write(l + "\n")
            f.write(f"\nSession: {session}\nDate Entered: {now}\nTotal Units: {total_units}\nTotal Q.Points: {total_qp}\nGPA: {round(gpa,2)}\n" + "-"*65 + "\n")
        # Save to MySQL too - GPA now, CGPA will be updated when you click Add to CGPA
        save_to_mysql(name, reg_no, session, level, sem, gpa, gpa, total_units, courses_for_mysql, age_range, gender)
        if failed:
            all_failed = load_failed_courses(reg_no)
            all_failed.setdefault(level, {}).setdefault(sem, {}).update(failed)
            save_failed_courses(reg_no, all_failed)
        else:
            all_failed = load_failed_courses(reg_no)
            for code in list(self.carry_over.keys()):
                if code not in failed:
                    for lvl in list(all_failed.keys()):
                        for s in list(all_failed[lvl].keys()):
                            if code in all_failed[lvl][s]:
                                del all_failed[lvl][s][code]
            save_failed_courses(reg_no, all_failed)
        messagebox.showinfo("GPA Calculated", f"GPA: {round(gpa,2)}\nUnits: {total_units}\nAge: {age_range} | Gender: {gender}\nSaved to {student_file.name} + MySQL")

    def add_to_cgpa(self):
        if not hasattr(self, 'last_gpa_data'):
            messagebox.showerror("Error", "Calculate GPA first, then Add to CGPA")
            return
        qp, units, gpa, lines, failed, now, courses_for_mysql, level, sem, age_range, gender = self.last_gpa_data
        self.total_qp_all += qp
        self.total_units_all += units
        cgpa = self.total_qp_all / self.total_units_all if self.total_units_all else 0
        reg_no = self.reg_entry.get().strip()
        name = self.name_entry.get().strip()
        session = self.session_entry.get().strip()
        student_file = get_student_file(reg_no)
        with open(student_file, "a", encoding="utf-8") as f:
            f.write(f"\nFINAL CGPA SO FAR: {round(cgpa,2)} | Total Units: {self.total_units_all} | Date: {now}\n{'='*65}\n")
        # Update MySQL with final CGPA as well
        save_to_mysql(name, reg_no, session, level, sem, gpa, cgpa, self.total_units_all, [], age_range, gender)
        self.result_text.insert(tk.END, f"\n>>> Added to CGPA Total: QP={self.total_qp_all}, Units={self.total_units_all}, CGPA={round(cgpa,2)} | Class: {get_class(cgpa)}\n")
        messagebox.showinfo("CGPA Updated", f"CGPA so far: {round(cgpa,2)}\nClass: {get_class(cgpa)}\n\nLoad another semester and Calculate GPA again to continue adding.")

    def view_results(self):
        reg_no = self.reg_entry.get().strip()
        if not validate_reg_no(reg_no):
            messagebox.showerror("Error", "Enter valid Reg No first")
            return
        student_file = get_student_file(reg_no)
        if not student_file.exists():
            messagebox.showinfo("No Record", f"No record for {reg_no}")
            return
        content = student_file.read_text(encoding="utf-8")
        failed = load_failed_courses(reg_no)
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, f"========== RESULTS FOR {reg_no} ==========\n")
        if failed:
            self.result_text.insert(tk.END, "\n--- PENDING CARRY-OVER ---\n")
            for lvl in failed:
                for sem in failed[lvl]:
                    for code, det in failed[lvl][sem].items():
                        self.result_text.insert(tk.END, f" {lvl}L Sem {sem}: {code} - {det[1]}\n")
        self.result_text.insert(tk.END, "\n" + content + "\n")
        cgpa_val = 0
        for line in content.splitlines():
            if "FINAL CGPA" in line or "FINAL CGPA SO FAR" in line:
                try:
                    cgpa_val = float(line.split(":")[1].strip().split()[0])
                except: pass
        if cgpa_val:
            self.result_text.insert(tk.END, f"\nYour Class: {get_class(cgpa_val)}\n")

if __name__ == "__main__":
    root = tk.Tk()
    app = CGPAApp(root)
    root.mainloop()