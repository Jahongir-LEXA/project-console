from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],           
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

kurslar = [
    {"name": "AI", "dars_soati": 0},
    {"name": "Sun’iy intellekt", "dars_soati": 0},
    {"name": "IELTS", "dars_soati": 0},
    {"name": "SAT", "dars_soati": 0},
    {"name": "Kompyuter savodxonligi", "dars_soati": 0},
    {"name": "Backend", "dars_soati": 0},
    {"name": "Frontend", "dars_soati": 0}
]

students = []

@app.post("/api/index")
async def terminal(request: Request):
    try:
        data = await request.json()
    except Exception:
        data = {}

    cmd = (data.get("input") or "").strip()
    state = data.get("state") or {}
    output = ""
    new_state = state.copy()

    if state.get("stage") is None:
        output = (
            "👤 Foydalanuvchi turi:\n"
            "1. Student\n"
            "2. Admin\n"
            "👉 Tanlang (raqam kiriting):"
        )
        new_state["stage"] = "choose_user"
        return JSONResponse({"output": output, "state": new_state})

    if state.get("stage") == "choose_user":
        if cmd == "1":
            output = (
                "📚 Student xizmatlari:\n"
                "1. Kurslarga yozilish\n"
                "2. Mening kurslarim\n"
                "3. Kurs darslarini ko‘rish\n"
                "4. Chiqish 🔚\n"
                "👉 Xizmatni tanlang:"
            )
            new_state["stage"] = "student_menu"
            new_state["user_type"] = "student"
        elif cmd == "2":
            output = "🔐 Admin parolini kiriting:"
            new_state["stage"] = "admin_pass"
            new_state["user_type"] = "admin"
        else:
            output = "❌ Noto‘g‘ri raqam. 1 yoki 2 ni kiriting."
        return JSONResponse({"output": output, "state": new_state})

    if state.get("stage") == "student_menu":
        if cmd == "1":
            output = "👤 Ism familiyangizni kiriting:"
            new_state["stage"] = "student_name"
        elif cmd == "2":
            output = "📂 Sizning kurslaringiz:\n"
            found = False
            for s in students:
                if s.get("name"):
                    kurs_info = ', '.join([f"{k['name']} ({k['dars_soati']} soat)" for k in s.get("kurslar", [])])
                    output += f"• {s['name']}: {kurs_info}\n"
                    found = True
            if not found:
                output += " (Hozircha kurslarga yozilgan student yo'q)\n"
            output += "\n📌 Yana xizmat tanlang:"
        elif cmd == "3":
            output = "🎓 Mavjud kurslar va dars soatlari:\n"
            for i, k in enumerate(kurslar, start=1):
                output += f"{i}. {k['name']} ({k['dars_soati']} soat)\n"
            output += "\n📌 Yana xizmat tanlang:"
        elif cmd == "4":
            output = "🔓 Student hisobidan chiqdingiz!"
            new_state = {}
        else:
            output = "❌ Noma’lum buyruq. 1-4 oralig‘ida raqam kiriting."
        return JSONResponse({"output": output, "state": new_state})

    if state.get("stage") == "student_name":
        new_state["student_name"] = cmd
        output = "📞 Telefon raqamingizni kiriting:"
        new_state["stage"] = "student_phone"
        return JSONResponse({"output": output, "state": new_state})

    if state.get("stage") == "student_phone":
        new_state["student_phone"] = cmd
        output = "📘 Mavjud kurslar:\n"
        for i, k in enumerate(kurslar, start=1):
            output += f"{i}. {k['name']} ({k['dars_soati']} soat)\n"
        output += "\n📌 Kurs raqamini kiriting:"
        new_state["stage"] = "student_course"
        return JSONResponse({"output": output, "state": new_state})

    if state.get("stage") == "student_course":
        try:
            kurs_idx = int(cmd) - 1
            if 0 <= kurs_idx < len(kurslar):
                student = {
                    "name": new_state.get("student_name"),
                    "phone": new_state.get("student_phone"),
                    "kurslar": [kurslar[kurs_idx]]
                }
                students.append(student)
                output = f"✅ {student['name']} muvaffaqiyatli {kurslar[kurs_idx]['name']} kursiga yozildi!\n\n📌 Student menyusiga qaytish:"
                new_state["stage"] = "student_menu"
            else:
                output = "❌ Noto‘g‘ri raqam. Qayta kiriting:"
        except:
            output = "❌ Noto‘g‘ri raqam. Qayta kiriting:"
        return JSONResponse({"output": output, "state": new_state})

    if state.get("stage") == "admin_pass":
        if cmd == "1234":
            output = (
                "🔑 Admin panel:\n"
                "1. Kurs qo‘shish ➕\n"
                "2. Dars qo‘shish 📝\n"
                "3. Kurslarni ko‘rish 📚\n"
                "4. Studentlarni ko‘rish 👥\n"
                "5. Chiqish 🔚\n"
                "👉 Xizmatni tanlang:"
            )
            new_state["stage"] = "admin_menu"
        else:
            output = "❌ Parol noto‘g‘ri! Qayta urinib ko‘ring:"
        return JSONResponse({"output": output, "state": new_state})

    if state.get("stage") == "admin_menu":
        if cmd == "1":
            output = "📘 Yangi kurs nomini kiriting:"
            new_state["stage"] = "admin_add_course"
        elif cmd == "2":
            output = "📚 Mavjud kurslar:\n"
            for i, k in enumerate(kurslar, start=1):
                output += f"{i}. {k['name']} ({k['dars_soati']} soat)\n"
            output += "\n📌 Qaysi kursga dars qo‘shmoqchisiz (raqam kiriting):"
            new_state["stage"] = "admin_add_lesson"
        elif cmd == "3":
            output = "📘 Mavjud kurslar:\n"
            for i, k in enumerate(kurslar, start=1):
                output += f"{i}. {k['name']} ({k['dars_soati']} soat)\n"
            output += "\n📌 Admin menyusiga qaytish:"
        elif cmd == "4":
            output = "👥 Studentlar ro‘yxati:\n"
            if not students:
                output += " (Hozircha studentlar ro'yxati bo'sh)\n"
            for i, s in enumerate(students, start=1):
                kurs_info = ', '.join([f"{k['name']} ({k['dars_soati']} soat)" for k in s.get("kurslar", [])])
                output += f"{i}. {s['name']}: {kurs_info}\n"
            output += "\n📌 Admin menyusiga qaytish:"
        elif cmd == "5":
            output = "🔓 Admin hisobidan chiqdingiz!"
            new_state = {}
        else:
            output = "❌ Noto‘g‘ri raqam. 1-5 oralig‘ida raqam kiriting."
        return JSONResponse({"output": output, "state": new_state})

    if state.get("stage") == "admin_add_course":
        if cmd:
            if not any(k['name'] == cmd for k in kurslar):
                kurslar.append({"name": cmd, "dars_soati": 0})
                output = f"✅ {cmd} kursi muvaffaqiyatli qo‘shildi!\n\n📌 Admin menyusiga qaytish:"
            else:
                output = f"⚠️ {cmd} kursi allaqachon mavjud!\n\n📌 Admin menyusiga qaytish:"
        else:
            output = "❌ Bo‘sh nom kiritildi, qayta urinib ko‘ring:"
        new_state["stage"] = "admin_menu"
        return JSONResponse({"output": output, "state": new_state})

    if state.get("stage") == "admin_add_lesson":
        try:
            kurs_idx = int(cmd) - 1
            if 0 <= kurs_idx < len(kurslar):
                output = f"⏱ Necha soatlik dars qo‘shmoqchisiz ({kurslar[kurs_idx]['name']}):"
                new_state["stage"] = "admin_add_lesson_hours"
                new_state["kurs_idx"] = kurs_idx
            else:
                output = "❌ Noto‘g‘ri raqam. Qayta kiriting:"
        except:
            output = "❌ Noto‘g‘ri raqam. Qayta urinib ko‘ring:"
        return JSONResponse({"output": output, "state": new_state})

    if state.get("stage") == "admin_add_lesson_hours":
        try:
            hours = int(cmd)
            kurs_idx = state.get("kurs_idx")
            if isinstance(kurs_idx, int) and 0 <= kurs_idx < len(kurslar):
                kurslar[kurs_idx]['dars_soati'] += hours
                output = f"✅ {hours} soat {kurslar[kurs_idx]['name']} kursiga qo‘shildi!\n\n📌 Admin menyusiga qaytish:"
            else:
                output = "❌ Noma’lum kurs, qayta urinib ko‘ring:"
        except:
            output = "❌ Noto‘g‘ri raqam. Qayta urinib ko‘ring:"
        new_state["stage"] = "admin_menu"
        new_state.pop("kurs_idx", None)
        return JSONResponse({"output": output, "state": new_state})

    return JSONResponse({"output": "❌ Noma’lum holat.", "state": new_state})
