from django.core.management.base import BaseCommand
import subprocess

class Command(BaseCommand):
    help = "Retrain ML models (content + collaborative)"

    def handle(self, *args, **kwargs):
        subprocess.run(["python", "scripts/export_interactions.py"])
        subprocess.run(["python", "scripts/train_content.py"])
        subprocess.run(["python", "scripts/train_collab_svd.py"])
        self.stdout.write(self.style.SUCCESS("✅ ML models retrained successfully"))
