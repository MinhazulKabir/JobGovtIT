from django.conf import settings
from django.db import models
from django.db.models import Q


class Category(models.Model):
    name = models.CharField(max_length=140, unique=True, verbose_name="বিষয়")
    name_bn = models.CharField(max_length=140, verbose_name="বাংলা নাম")
    slug = models.SlugField(max_length=160, unique=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("sort_order", "name")
        verbose_name = "বিষয়"
        verbose_name_plural = "বিষয়সমূহ"

    def __str__(self):
        return self.name_bn or self.name


class QuestionGroup(models.Model):
    class GroupType(models.TextChoices):
        TOPIC = "topic", "বিষয়ভিত্তিক"
        EXAM = "exam", "পরীক্ষাভিত্তিক"

    title = models.CharField(max_length=180, verbose_name="শিরোনাম")
    title_bn = models.CharField(max_length=180, blank=True, verbose_name="বাংলা শিরোনাম")
    slug = models.SlugField(max_length=200, unique=True)
    group_type = models.CharField(max_length=12, choices=GroupType.choices, db_index=True)
    questions = models.ManyToManyField("Question", related_name="groups", blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("group_type", "sort_order", "title")
        verbose_name = "MCQ গ্রুপ"
        verbose_name_plural = "MCQ গ্রুপসমূহ"

    def __str__(self):
        return self.title_bn or self.title


class WrittenCollection(models.Model):
    name = models.CharField(max_length=160, verbose_name="শিরোনাম")
    name_bn = models.CharField(max_length=160, verbose_name="বাংলা শিরোনাম")
    slug = models.SlugField(max_length=180, unique=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("sort_order", "name")
        verbose_name = "Written বিভাগ"
        verbose_name_plural = "Written বিভাগসমূহ"

    def __str__(self):
        return self.name_bn


class WrittenResource(models.Model):
    collection = models.ForeignKey(
        WrittenCollection,
        on_delete=models.CASCADE,
        related_name="resources",
        verbose_name="বিভাগ",
    )
    title = models.CharField(max_length=240, verbose_name="শিরোনাম")
    title_bn = models.CharField(max_length=240, blank=True, verbose_name="বাংলা শিরোনাম")
    slug = models.SlugField(max_length=220, unique=True)
    intro = models.TextField(blank=True, verbose_name="সংক্ষিপ্ত পরিচিতি")
    content_html = models.TextField(blank=True, verbose_name="লেখা")
    source_page = models.CharField(max_length=255, blank=True, verbose_name="উৎস পেজ")
    is_available = models.BooleanField(default=True, verbose_name="লেখা পাওয়া যায়")
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("sort_order", "title")
        verbose_name = "Written লেখা"
        verbose_name_plural = "Written লেখাসমূহ"

    def __str__(self):
        return self.title_bn or self.title


class Question(models.Model):
    external_key = models.CharField(max_length=64, unique=True, verbose_name="প্রশ্ন নম্বর")
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="questions",
        verbose_name="বিষয়",
    )
    prompt = models.TextField(verbose_name="প্রশ্ন")
    explanation = models.TextField(blank=True, verbose_name="মূল ব্যাখ্যা")
    explanation_bn = models.TextField(blank=True, verbose_name="বাংলা ব্যাখ্যা")
    source_label = models.CharField(max_length=250, blank=True, verbose_name="পরীক্ষা/উৎস")
    origin_page = models.CharField(max_length=255, blank=True, verbose_name="ডেটা পেজ")
    image_path = models.CharField(max_length=255, blank=True, verbose_name="প্রশ্নের ছবির পথ")
    correct_index = models.PositiveSmallIntegerField(verbose_name="সঠিক অপশন")
    is_active = models.BooleanField(default=True, db_index=True, verbose_name="সক্রিয়")

    class Meta:
        ordering = ("category__sort_order", "id")
        indexes = [models.Index(fields=("category", "is_active"), name="question_category_active_idx")]
        constraints = [
            models.CheckConstraint(
                condition=Q(correct_index__gte=1) & Q(correct_index__lte=5),
                name="question_correct_index_valid",
            ),
        ]
        verbose_name = "MCQ প্রশ্ন"
        verbose_name_plural = "MCQ প্রশ্নসমূহ"

    def __str__(self):
        return self.prompt[:90]

    @property
    def correct_choice(self):
        if "choices" in self._prefetched_objects_cache:
            return next(
                (choice for choice in self._prefetched_objects_cache["choices"] if choice.position == self.correct_index),
                None,
            )
        return self.choices.filter(position=self.correct_index).first()


class Choice(models.Model):
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="choices",
        verbose_name="প্রশ্ন",
    )
    position = models.PositiveSmallIntegerField(verbose_name="ক্রম")
    text = models.TextField(verbose_name="অপশন")

    class Meta:
        ordering = ("position",)
        constraints = [
            models.UniqueConstraint(fields=("question", "position"), name="choice_question_position_unique"),
            models.CheckConstraint(
                condition=Q(position__gte=1) & Q(position__lte=5),
                name="choice_position_valid",
            ),
        ]
        verbose_name = "অপশন"
        verbose_name_plural = "অপশনসমূহ"

    def __str__(self):
        return f"{self.question_id}: {self.position}. {self.text[:60]}"

    @property
    def letter(self):
        return chr(64 + self.position)


class QuestionAttempt(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="question_attempts",
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="attempts",
    )
    selected_index = models.PositiveSmallIntegerField()
    is_correct = models.BooleanField(default=False)
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-attempted_at", "-id")
        indexes = [
            models.Index(fields=("user", "question", "-attempted_at"), name="attempt_user_question_time_idx"),
            models.Index(fields=("user", "is_correct"), name="attempt_user_correct_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(selected_index__gte=1) & Q(selected_index__lte=5),
                name="attempt_selected_index_valid",
            ),
        ]


class Bookmark(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="question_bookmarks",
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(fields=("user", "question"), name="bookmark_user_question_unique"),
        ]
