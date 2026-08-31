from django.db import models

class Conversion(models.Model):
    MODE_CHOICES = [
        ("provider", "Provider"),
        ("citizen", "Citizen"),
    ]
    mode = models.CharField(max_length=20, choices=MODE_CHOICES)
    input_text = models.TextField(blank=True)
    output_text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.mode}: {self.input_text[:40]}"
