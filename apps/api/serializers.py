from rest_framework import serializers
from apps.core.models import SiteSettings, ContactMessage
from apps.projects.models import Project
from apps.skills.models import Skill, Certification
from apps.experience.models import Experience
from apps.analytics.models import PageView


class SiteSettingsSerializer(serializers.ModelSerializer):
    profile_photo_url = serializers.SerializerMethodField()
    cv_file_url = serializers.SerializerMethodField()

    class Meta:
        model = SiteSettings
        fields = [
            'owner_name', 'professional_title', 'bio', 'city', 'country',
            'email', 'phone', 'github_url', 'linkedin_url', 'available_for_work',
            'years_experience', 'projects_count', 'profile_photo_url', 'cv_file_url',
        ]

    def get_profile_photo_url(self, obj):
        if obj.profile_photo:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.profile_photo.url) if request else obj.profile_photo.url
        return None

    def get_cv_file_url(self, obj):
        if obj.cv_file:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.cv_file.url) if request else obj.cv_file.url
        return None


class ProjectSerializer(serializers.ModelSerializer):
    stack_list = serializers.SerializerMethodField()
    thumbnail_url = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            'id', 'title', 'slug', 'category', 'short_description', 'description',
            'tech_stack', 'stack_list', 'thumbnail_url', 'github_url', 'live_url',
            'featured', 'order',
        ]

    def get_stack_list(self, obj):
        return obj.get_stack_list()

    def get_thumbnail_url(self, obj):
        if obj.thumbnail:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.thumbnail.url) if request else obj.thumbnail.url
        return None


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ['id', 'name', 'percentage', 'color', 'order']


class CertificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Certification
        fields = ['id', 'name', 'issuer', 'year', 'credential_url', 'badge_color']


class ExperienceSerializer(serializers.ModelSerializer):
    period = serializers.SerializerMethodField()

    class Meta:
        model = Experience
        fields = ['id', 'type', 'role', 'company', 'location', 'description', 'period', 'current', 'color']

    def get_period(self, obj):
        return obj.get_period()


class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']


class AdminMessageSerializer(serializers.ModelSerializer):
    created_at = serializers.DateTimeField(format='%d/%m/%Y %H:%M', read_only=True)

    class Meta:
        model = ContactMessage
        fields = ['id', 'name', 'email', 'subject', 'message', 'read', 'created_at']


class AnalyticsSummarySerializer(serializers.Serializer):
    total_views_30d = serializers.IntegerField()
    unique_visitors_30d = serializers.IntegerField()
    today_views = serializers.IntegerField()
    devices = serializers.ListField()
    top_pages = serializers.ListField()
    daily_data = serializers.ListField()
