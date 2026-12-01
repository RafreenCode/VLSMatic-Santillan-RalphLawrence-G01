"""Create public course demonstration data without replacing existing records."""

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import GroupMembership, Role, User, WorkspaceGroup
from network_projects.models import NetworkProject, SubnetRequirement
from network_projects.services import allocate_project


DEMO_ACCOUNTS = (
    ("demo_student", "demo.student@example.com", User.Role.USER, "Student-Demo-327!"),
    ("demo_admin", "demo.admin@example.com", User.Role.ADMIN, "Admin-Demo-327!"),
)


class Command(BaseCommand):
    help = "Create dedicated public demo accounts, a group, and a saved VLSM plan (idempotent)."

    @transaction.atomic
    def handle(self, *args, **options):
        for code, name in User.Role.choices:
            Role.objects.get_or_create(code=code, defaults={"name": name})
        accounts = {}
        for username, email, role, password in DEMO_ACCOUNTS:
            user = User.objects.filter(username__iexact=username).first()
            if user is not None:
                # Do not turn a pre-existing real account into a public test account.
                if (
                    user.username != username or user.email != email or user.role != role
                    or user.is_superuser or not user.is_active or not user.check_password(password)
                ):
                    raise CommandError(
                        f"Demo username {username} is already in use or its credentials changed; "
                        "no existing account was modified."
                    )
            else:
                if User.objects.filter(email__iexact=email).exists():
                    raise CommandError(f"Demo email for {username} is already in use; no records were modified.")
                user = User.objects.create_user(
                    username=username, email=email, password=password, role_record_id=role,
                    first_name="Demo", last_name="Administrator" if role == User.Role.ADMIN else "Student",
                    is_staff=False, is_superuser=False,
                )
            accounts[role] = user

        student, admin = accounts[User.Role.USER], accounts[User.Role.ADMIN]
        group = WorkspaceGroup.objects.filter(name__iexact="PD4 Demonstration Group").first()
        if group is None:
            group = WorkspaceGroup.objects.create(
                name="PD4 Demonstration Group", created_by=admin,
                description="Course demonstration workspace for saved IPv4 subnet plans.",
            )
        elif group.created_by_id != admin.pk:
            raise CommandError("The demo group name is already in use; no records were modified.")
        GroupMembership.objects.get_or_create(group=group, user=student, defaults={"added_by": admin})

        project = NetworkProject.objects.filter(owner=student, name__iexact="PD4 Campus Network").first()
        if project is None:
            project = NetworkProject.objects.create(
                owner=student, name="PD4 Campus Network", base_network="192.168.10.0", prefix_length=24,
                description="Demonstrates largest-first allocation for laboratory, faculty, and printer subnets.",
            )
            for order, (name, hosts) in enumerate((("Laboratory", 100), ("Faculty", 30), ("Printers", 10))):
                SubnetRequirement.objects.create(
                    project=project, name=name, required_hosts=hosts, sort_order=order,
                )
            allocate_project(project)
        self.stdout.write(self.style.SUCCESS(
            "Demo data ready. Existing accounts, passwords, groups, and plans were preserved."
        ))
