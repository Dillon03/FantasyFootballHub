from django import forms
from .models import Player, FantasyTeam


class FantasyTeamForm(forms.ModelForm):
    class Meta:
        model = FantasyTeam
        fields = ["name"]


class PlayerForm(forms.ModelForm):
    class Meta:
        model = Player
        fields = ["team", "name", "nfl_team", "position", "is_starter"]