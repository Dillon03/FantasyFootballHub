from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import FantasyTeam, Player


class FantasyFootballHubTests(TestCase):

    def setUp(self):
        self.client = Client()

        self.user = User.objects.create_user(
            username="testuser",
            password="FantasyTest2026!"
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            password="OtherTest2026!"
        )

        self.team = FantasyTeam.objects.create(
            name="Test Team",
            owner=self.user
        )

        self.other_team = FantasyTeam.objects.create(
            name="Other Team",
            owner=self.other_user
        )

        self.player = Player.objects.create(
            team=self.team,
            name="James Cook",
            nfl_team="Buffalo Bills",
            position="RB",
            is_starter=True
        )

        self.client.force_login(self.user)

    # Authentication tests

    def test_user_registration(self):
        self.client.logout()

        self.client.post(reverse("register"), {
            "username": "newuser",
            "password1": "NewFantasy2026!",
            "password2": "NewFantasy2026!"
        })

        self.assertTrue(
            User.objects.filter(username="newuser").exists()
        )

    def test_duplicate_username_rejected(self):
        self.client.logout()

        self.client.post(reverse("register"), {
            "username": "testuser",
            "password1": "NewFantasy2026!",
            "password2": "NewFantasy2026!"
        })

        self.assertEqual(
            User.objects.filter(username="testuser").count(), 1
        )

    def test_weak_password_rejected(self):
        self.client.logout()

        self.client.post(reverse("register"), {
            "username": "weakuser",
            "password1": "12345678",
            "password2": "12345678"
        })

        self.assertFalse(
            User.objects.filter(username="weakuser").exists()
        )

    def test_login(self):
        self.client.logout()

        response = self.client.post(reverse("login"), {
            "username": "testuser",
            "password": "FantasyTest2026!"
        })

        self.assertRedirects(response, reverse("home"))

    def test_logout(self):
        self.client.post(reverse("logout"))

        self.assertNotIn(
            "_auth_user_id", self.client.session
        )

    def test_unauthenticated_access(self):
        self.client.logout()

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 302)

    # Team management tests

    def test_create_team(self):
        self.client.post(reverse("create_team"), {
            "name": "New Fantasy Team"
        })

        self.assertTrue(
            FantasyTeam.objects.filter(
                name="New Fantasy Team",
                owner=self.user
            ).exists()
        )

    def test_dashboard_team_ownership(self):
        response = self.client.get(reverse("home"))

        self.assertContains(response, "Test Team")
        self.assertNotContains(response, "Other Team")

    def test_manage_own_roster(self):
        response = self.client.get(
            reverse("manage_roster", args=[self.team.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "James Cook")

    # Player management tests

    def test_add_player(self):
        self.client.post(reverse("add_player"), {
            "team": self.team.id,
            "name": "Josh Allen",
            "nfl_team": "Buffalo Bills",
            "position": "QB",
            "is_starter": True
        })

        self.assertTrue(
            Player.objects.filter(
                name="Josh Allen",
                team=self.team
            ).exists()
        )

    def test_edit_player(self):
        self.client.post(
            reverse("edit_player", args=[self.player.id]),
            {
                "team": self.team.id,
                "name": "James Cook Updated",
                "nfl_team": "Buffalo Bills",
                "position": "RB",
                "is_starter": True
            }
        )

        self.player.refresh_from_db()

        self.assertEqual(
            self.player.name, "James Cook Updated"
        )

    def test_remove_player(self):
        self.client.post(
            reverse("remove_player", args=[self.player.id])
        )

        self.assertFalse(
            Player.objects.filter(id=self.player.id).exists()
        )

    def test_get_does_not_remove_player(self):
        self.client.get(
            reverse("remove_player", args=[self.player.id])
        )

        self.assertTrue(
            Player.objects.filter(id=self.player.id).exists()
        )

    def test_change_starter_to_bench(self):
        self.client.post(
            reverse("edit_player", args=[self.player.id]),
            {
                "team": self.team.id,
                "name": "James Cook",
                "nfl_team": "Buffalo Bills",
                "position": "RB",
                "is_starter": False
            }
        )

        self.player.refresh_from_db()

        self.assertFalse(self.player.is_starter)

    # Authorization tests

    def test_unauthorized_roster_access(self):
        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse("manage_roster", args=[self.team.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_unauthorized_player_edit(self):
        self.client.force_login(self.other_user)

        response = self.client.post(
            reverse("edit_player", args=[self.player.id]),
            {
                "team": self.other_team.id,
                "name": "Unauthorized Change",
                "nfl_team": "Buffalo Bills",
                "position": "RB"
            }
        )

        self.assertEqual(response.status_code, 404)

        self.player.refresh_from_db()
        self.assertEqual(self.player.name, "James Cook")

    def test_unauthorized_player_removal(self):
        self.client.force_login(self.other_user)

        response = self.client.post(
            reverse("remove_player", args=[self.player.id])
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            Player.objects.filter(id=self.player.id).exists()
        )

    def test_add_player_to_other_users_team(self):
        self.client.post(reverse("add_player"), {
            "team": self.other_team.id,
            "name": "Unauthorized Player",
            "nfl_team": "Buffalo Bills",
            "position": "QB"
        })

        self.assertFalse(
            Player.objects.filter(
                name="Unauthorized Player"
            ).exists()
        )

    def test_unauthorized_player_transfer(self):
        self.client.post(
            reverse("edit_player", args=[self.player.id]),
            {
                "team": self.other_team.id,
                "name": "James Cook",
                "nfl_team": "Buffalo Bills",
                "position": "RB"
            }
        )

        self.player.refresh_from_db()

        self.assertEqual(self.player.team, self.team)

    # Input validation tests

    def test_empty_team_name_rejected(self):
        original_count = FantasyTeam.objects.count()

        self.client.post(reverse("create_team"), {
            "name": ""
        })

        self.assertEqual(
            FantasyTeam.objects.count(), original_count
        )

    def test_long_team_name_rejected(self):
        original_count = FantasyTeam.objects.count()

        self.client.post(reverse("create_team"), {
            "name": "A" * 101
        })

        self.assertEqual(
            FantasyTeam.objects.count(), original_count
        )

    def test_empty_player_name_rejected(self):
        original_count = Player.objects.count()

        self.client.post(reverse("add_player"), {
            "team": self.team.id,
            "name": "",
            "nfl_team": "Buffalo Bills",
            "position": "QB"
        })

        self.assertEqual(
            Player.objects.count(), original_count
        )

    def test_long_player_name_rejected(self):
        original_count = Player.objects.count()

        self.client.post(reverse("add_player"), {
            "team": self.team.id,
            "name": "A" * 101,
            "nfl_team": "Buffalo Bills",
            "position": "QB"
        })

        self.assertEqual(
            Player.objects.count(), original_count
        )

    def test_invalid_position_rejected(self):
        original_count = Player.objects.count()

        self.client.post(reverse("add_player"), {
            "team": self.team.id,
            "name": "Invalid Player",
            "nfl_team": "Buffalo Bills",
            "position": "INVALID"
        })

        self.assertEqual(
            Player.objects.count(), original_count
        )

    # Malicious input tests

    def test_xss_protection(self):
        payload = "<script>alert('XSS Test')</script>"

        self.client.post(reverse("create_team"), {
            "name": payload
        })

        response = self.client.get(reverse("home"))

        self.assertContains(response, "&lt;script&gt;")
        self.assertNotContains(response, payload)

    def test_sql_injection_input(self):
        payload = "' OR '1'='1"

        self.client.post(reverse("create_team"), {
            "name": payload
        })

        self.assertTrue(
            FantasyTeam.objects.filter(
                name=payload,
                owner=self.user
            ).exists()
        )

        self.assertTrue(
            FantasyTeam.objects.filter(
                id=self.other_team.id,
                owner=self.other_user
            ).exists()
        )

        response = self.client.get(reverse("home"))
        self.assertNotContains(response, "Other Team")

    def test_login_rate_limiting(self):
        self.client.logout()

        for _ in range(5):
            self.client.post(reverse("login"), {
                "username": "testuser",
                "password": "IncorrectPassword"
            })

        self.client.post(reverse("login"), {
            "username": "testuser",
            "password": "FantasyTest2026!"
        })

        self.assertNotIn(
            "_auth_user_id", self.client.session
        )

    def test_csrf_protection(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)

        response = csrf_client.post(
            reverse("create_team"),
            {"name": "CSRF Test Team"}
        )

        self.assertEqual(response.status_code, 403)

        self.assertFalse(
            FantasyTeam.objects.filter(
                name="CSRF Test Team"
            ).exists()
        )
