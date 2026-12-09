# MCQ পাঠশালা

আগের IT Job QnS সাইটের স্থানীয় mirror থেকে তৈরি বাংলা Django অ্যাপ। আগের মতো MCQ বিষয় ও পরীক্ষা ধরে গ্রুপ করা আছে; আলাদা **Written** বিভাগে প্রশ্নপত্র ও সমাধান পড়া যায়। কোনো পুরোনো বাইরের সাইটে না গিয়ে সব লিংক এই প্রজেক্টের পেজে খোলে।

## কী আছে

- Django `6.1.4` এবং SQLite-ভিত্তিক গোছানো ডেটাবেস।
- ৩১টি বিষয়ে ২,১৫৯টি স্বতন্ত্র MCQ; ১২টি মূল বিষয়ভিত্তিক ও ১৫টি পরীক্ষাভিত্তিক গ্রুপ।
- সাইন ইন করা ব্যবহারকারীর উত্তর-চেষ্টা আলাদাভাবে সংরক্ষণ হয়। ভুল হওয়া প্রশ্ন পরে তার নিজের তালিকায় লাল চিহ্নে দেখা যায়; সঠিকভাবে আবার দিলেও আগের চেষ্টার ইতিহাস থাকে।
- MCQ-কে পছন্দে রাখা, পছন্দের তালিকা দেখা, প্রশ্ন খোঁজা, বিষয় বা পরীক্ষার উৎস ধরে প্রশ্ন দেখা এবং অপশনে উত্তর দেওয়া যায়। Written পেজের লেখা কপি করা যায়।
- Written-এ ব্যাংক, ব্যাংক পদভিত্তিক, BPSC, বিদ্যুৎ, গ্যাস, অন্যান্য প্রতিষ্ঠান ও NTRCA বিভাগে ১০২টি স্থানীয় প্রশ্নপত্র/লেখা আছে। আরও ১৩টি পুরোনো Written Exam পেজের মূল লেখা mirror-এ পাসওয়ার্ড বা সাবস্ক্রিপশন দিয়ে বন্ধ ছিল—সেগুলোতে অনুমান করে প্রশ্ন-উত্তর না লিখে এই সীমাবদ্ধতা দেখানো হয়।
- পেজে ব্যবহৃত ছবি স্থানীয় ফাইলে রাখা হয়েছে। প্রশ্নের ছবিতে ক্লিক করলে বড় করে দেখা যায়।
- সাদা রঙকে প্রাধান্য দিয়ে responsive বাংলা UI; ভুল URL-এর জন্য নিজস্ব 404 পেজ।

## প্রজেক্ট চালু করা

Python `3.12` বা নতুন সংস্করণ এবং pip লাগবে। প্রথমবার চালাতে ইন্টারনেট থেকে Django ইনস্টল হবে।

### macOS / Linux

টার্মিনালে প্রজেক্ট ফোল্ডারে গিয়ে চালান:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata data/question_bank.json
python manage.py loaddata data/question_groups.json
python manage.py loaddata data/written_content.json
python manage.py seed_demo_users
python manage.py runserver
```

ব্রাউজারে [http://127.0.0.1:8000/](http://127.0.0.1:8000/) খুলুন। অ্যাডমিন প্যানেল: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/).

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py manage.py migrate
py manage.py loaddata data/question_bank.json
py manage.py loaddata data/question_groups.json
py manage.py loaddata data/written_content.json
py manage.py seed_demo_users
py manage.py runserver
```

## ডেমো অ্যাকাউন্ট

`seed_demo_users` কমান্ডে এই চারটি অ্যাকাউন্ট তৈরি হয়। আগে থেকে থাকলে কমান্ডটি পাসওয়ার্ড বদলায় না।

| ধরন | ইউজারনেম | পাসওয়ার্ড |
|---|---|---|
| অ্যাডমিন | `admin` | `Admin-Study-2026!` |
| শিক্ষার্থী | `learner01` | `Learner-One-2026!` |
| শিক্ষার্থী | `learner02` | `Learner-Two-2026!` |
| শিক্ষার্থী | `learner03` | `Learner-Three-2026!` |

লোকাল ডেমোর বাইরে ব্যবহার করলে পাসওয়ার্ড বদলে নিন। ডেমো পাসওয়ার্ড নতুন করে সেট করতে:

```bash
python manage.py seed_demo_users --reset-passwords
```

## উত্তর ও ব্যাখ্যা

MCQ-র উত্তর-সূচি, মূল উৎসের ব্যাখ্যা এবং বাংলা ব্যাখ্যা রাখা হয়েছে। বাংলায় ব্যাখ্যা না থাকা ২,১৪৯টি ব্যাখ্যা উৎসের ইংরেজি লেখা থেকে মেশিন অনুবাদ করে যোগ করা হয়েছে; অনুবাদে কিছু কারিগরি শব্দ যাচাই বা সংশোধনের প্রয়োজন হতে পারে। মূল ইংরেজি ব্যাখ্যাটি প্রতিটি প্রশ্নের “উৎসের বিস্তারিত ব্যাখ্যা দেখুন” অংশে পাওয়া যাবে। আগে পাওয়া উত্তর-সূচির পাঁচটি বিরোধ/ভুল যাচাই করে ঠিক করা হয়েছে—DAG/topological sort, transaction atomicity, Oracle `DB_BLOCK_SIZE`, Layer-3 switch এবং FIFO page replacement। সব ২,১৫৯টি উত্তর আলাদাভাবে বাইরের সূত্র দিয়ে পুনরায় যাচাই করা হয়েছে—এমন দাবি করা হচ্ছে না।

## ডেটা ও ডেটাবেস

- `data/question_bank.json`: বিষয়, MCQ, অপশন ও উত্তর।
- `data/question_groups.json`: বিষয়ভিত্তিক ও পরীক্ষাভিত্তিক MCQ গ্রুপ।
- `data/written_content.json`: Written বিভাগ ও স্থানীয় প্রশ্নপত্র।
- `static/question-images/` এবং `static/written-media/`: স্থানীয় প্রশ্ন ও পেজের ছবি।

ডেটাবেস একেবারে নতুন করে বানাতে `db.sqlite3` মুছে `migrate`, তিনটি `loaddata` কমান্ড এবং `seed_demo_users` চালান। SQLite ডেটাবেসটি ZIP বা GitHub-এ দেওয়া হয় না; প্রয়োজনীয় সব ডেটা JSON ফিক্সচারে আছে।

## GitHub-এ আপলোড

এই ফোল্ডারটিকে repository root হিসেবে ব্যবহার করুন:

```bash
git init
git add .
git commit -m "Build Bengali IT practice site with Django"
git branch -M main
git remote add origin <your-github-repository-url>
git push -u origin main
```

`.gitignore` ভার্চুয়াল এনভায়রনমেন্ট, SQLite ডেটাবেস, `staticfiles/`, গোপন `.env` ও অস্থায়ী ফাইল বাদ রাখে। ডেপ্লয় করার আগে `.env.example` দেখে নিজস্ব `SECRET_KEY`, `DJANGO_DEBUG=0` এবং অনুমোদিত `DJANGO_ALLOWED_HOSTS` সেট করুন; `.env` কখনো repository-তে যোগ করবেন না।

## সংস্করণ

- Python `3.12+`
- Django `6.1.4`
- SQLite
