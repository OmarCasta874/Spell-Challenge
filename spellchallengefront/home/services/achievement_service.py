from django.db import transaction
from django.utils import timezone

from home.models import Alumno_Insignia, Insignia, Notificacion

@transaction.atomic
def unlock_achievement(alumno, insignia_clave, request=None):
    """
    Desbloquea una insignia para un estudiante y genera
    una notificación si es la primera vez que la obtiene.

    También comprueba automáticamente si el estudiante
    cumple los requisitos de la insignia secreta INS28.
    """

    insignia = Insignia.objects.get(clave=insignia_clave)

    relacion, creada = Alumno_Insignia.objects.get_or_create(
        alumno=alumno,
        insignia=insignia,
        defaults={
            'fecha_obtenida': timezone.localdate()
        }
    )

    if creada:
        Notificacion.objects.create(
            alumno=alumno,
            tipo='ACHIEVEMENT',
            titulo=f'New Achievement: {insignia.nombre}',
            mensaje=(
                f'You earned the {insignia.nombre}. '
                f'{insignia.descripcion}'
            ),
            insignia=insignia
        )

    # MENSAJE ESPECIAL DE BEENARY - INS28
    if creada and insignia_clave == 'INS28' and request is not None:
        mascot_message = {
            'title': 'A Secret Has Been Revealed!',
            'text': (
                "Congratulations! You've discovered The Hidden Hive, "
                "a secret achievement awarded to those who have earned "
                "five special achievements. Your dedication, skills, "
                "and perseverance have led you to uncover this hidden "
                "treasure. Welcome to the Hidden Hive!"
            )
        }

        request._mascot_message = mascot_message

        # Respaldo para páginas que no utilizan AJAX.
        if request.headers.get('X-Requested-With') != 'XMLHttpRequest':
            request.session['mascot_msg'] = mascot_message

    # INS28 - THE HIDDEN HIVE
    if insignia_clave != 'INS28':
        required_achievements = {
            'INS09',
            'INS12',
            'INS15',
            'INS19',
            'INS24',
        }

        earned_achievements = set(
            Alumno_Insignia.objects.filter(
                alumno=alumno,
                insignia__clave__in=required_achievements
            ).values_list(
                'insignia__clave',
                flat=True
            )
        )

        if required_achievements.issubset(earned_achievements):
            unlock_achievement(
                alumno,
                'INS28',
                request=request
            )

    return creada