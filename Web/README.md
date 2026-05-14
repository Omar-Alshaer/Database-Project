# Bibliotheca Event Management System - Web Bonus

مشروع ويب متصل بـ `MySQL` لإدارة events الخاصة بـ Bibliotheca Alexandrina.

## الأدوات

- `Python Flask`
- `MySQL`
- `HTML / CSS / JavaScript`
- `SQL Views`

## تشغيل المشروع على Windows

افتح `Command Prompt` أو `PowerShell` داخل فولدر `Web`.

### 1. اعمل virtual environment

```bat
python -m venv .venv
```

### 2. فعّل البيئة

Command Prompt:

```bat
.venv\Scripts\activate
```

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

لو PowerShell رفض التفعيل:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 3. ثبّت المكتبات

```bat
python -m pip install -r requirements.txt
```

### 4. اعمل ملف الإعدادات

Command Prompt:

```bat
copy .env.example .env
```

PowerShell:

```powershell
Copy-Item .env.example .env
```

افتح `.env` واكتب باسورد MySQL:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=BibliothecaEventDB
FLASK_SECRET_KEY=change-this-secret
```

### 5. أنشئ الداتابيز أول مرة فقط

```bat
mysql -u root -p < sql\final_corrected_with_views.sql
```

مهم: الأمر ده بيمسح الداتابيز القديمة ويعملها من الأول، لأنه يحتوي على `DROP DATABASE`.

### 6. شغّل الموقع

```bat
python -m flask --app app run --debug --port 5001
```

افتح:

```text
http://127.0.0.1:5001
```

## التشغيل اليومي

بعد أول setup، شغل الموقع فقط:

```bat
cd "C:\Path\To\Web"
.venv\Scripts\activate
python -m flask --app app run --debug --port 5001
```

لا تشغل ملف SQL كل مرة حتى لا تمسح البيانات.

## الصفحات

- `/` Dashboard
- `/organizers`
- `/venues`
- `/events`
- `/attendees`
- `/payments`
- `/register`
- `/reports`
- `/query`
- `/upload`

## ملاحظات

- الموقع يدعم CRUD كامل: `INSERT`, `SELECT`, `UPDATE`, `DELETE`.
- التقارير مبنية على SQL views.
- صفحة `Query Lab` تسمح فقط بـ read-only queries مثل `SELECT` و `DESCRIBE`.
- ملف `.env` لا يتم رفعه على Git لأنه يحتوي على password.
