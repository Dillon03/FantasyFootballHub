from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from rosters.models import FantasyTeam, Player


class Command(BaseCommand):
    help = "Create sample fantasy football data for an existing user."

    def add_arguments(self, parser):
        parser.add_argument("username", type=str)

    def handle(self, *args, **options):
        username = options["username"]

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise CommandError("User does not exist. Register an account first.")

        team, created = FantasyTeam.objects.get_or_create(
            name="Demo Fantasy Team",
            owner=user
        )

        players = [
            ("Josh Allen", "Buffalo Bills", "QB", True),
            ("James Cook", "Buffalo Bills", "RB", True),
            ("Justin Jefferson", "Minnesota Vikings", "WR", True),
            ("Ja'Marr Chase", "Cincinnati Bengals", "WR", True),
            ("Travis Kelce", "Kansas City Chiefs", "TE", False),
        ]

        for name, nfl_team, position, is_starter in players:
            Player.objects.get_or_create(
                team=team,
                name=name,
                defaults={
                    "nfl_team": nfl_team,
                    "position": position,
                    "is_starter": is_starter,
                }
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo data successfully prepared for {username}."
            )
        )