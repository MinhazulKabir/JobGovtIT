from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "ডেমো ব্যবহারের জন্য চারটি অ্যাকাউন্ট তৈরি করুন।"

    ACCOUNTS = (
        ("admin", "Admin-Study-2026!", True),
        ("learner01", "Learner-One-2026!", False),
        ("learner02", "Learner-Two-2026!", False),
        ("learner03", "Learner-Three-2026!", False),
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset-passwords",
            action="store_true",
            help="আগে থেকে থাকা ডেমো অ্যাকাউন্টের পাসওয়ার্ডও নতুন করে সেট করুন।",
        )

    def handle(self, *args, **options):
        user_model = get_user_model()
        for username, password, is_admin in self.ACCOUNTS:
            user, created = user_model.objects.get_or_create(
                username=username,
                defaults={"is_staff": is_admin, "is_superuser": is_admin},
            )
            if created or options["reset_passwords"]:
                user.set_password(password)
            if is_admin:
                user.is_staff = True
                user.is_superuser = True
            user.save()
            status = "তৈরি" if created else "আগে থেকেই আছে"
            self.stdout.write(f"{username}: {status}")
        self.stdout.write(self.style.SUCCESS("ডেমো অ্যাকাউন্ট প্রস্তুত।"))
