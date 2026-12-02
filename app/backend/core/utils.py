from datetime import date

CYCLE_SIZE = 5
TOTAL_CYCLES = 5

REWARD_CYCLES = [
    {
        'cycle': 1,
        'prize': 'Una cerveza',
        'icon': '🍺',
        'description': '1 schop artesanal de la casa',
    },
    {
        'cycle': 2,
        'prize': 'Dos cervezas',
        'icon': '🍺🍺',
        'description': '2 schops artesanales para compartir',
    },
    {
        'cycle': 3,
        'prize': 'Una tabla',
        'icon': '🧀🥩',
        'description': 'Tabla de picoteo y fiambres Loggia',
    },
    {
        'cycle': 4,
        'prize': 'Una pizza familiar',
        'icon': '🍕',
        'description': 'Pizza familiar artesanal a elección',
    },
    {
        'cycle': 5,
        'prize': 'Tabla + Cerveza',
        'icon': '🧀🥩🍺',
        'description': 'Gran tabla de la casa + schops de cortesía',
    },
]


def calculate_cycle_data(total_visits):
    if total_visits <= 0:
        cycle_num = 1
        points = 0
        unlocked = False
    elif total_visits % CYCLE_SIZE == 0:
        points = CYCLE_SIZE
        # At multiple of 5, unlocked the reward of that cycle
        cycle_num = min(TOTAL_CYCLES, total_visits // CYCLE_SIZE)
        unlocked = True
    else:
        points = total_visits % CYCLE_SIZE
        cycle_num = min(TOTAL_CYCLES, (total_visits // CYCLE_SIZE) + 1)
        unlocked = False

    cycle_info = REWARD_CYCLES[cycle_num - 1]

    all_cycles = []
    for c in REWARD_CYCLES:
        c_num = c['cycle']
        if c_num < cycle_num:
            cycle_status = 'completed'
        elif c_num == cycle_num:
            cycle_status = 'unlocked' if unlocked else 'in_progress'
        else:
            cycle_status = 'locked'

        all_cycles.append({
            **c,
            'status': cycle_status,
            'is_current': c_num == cycle_num,
            'is_completed': c_num < cycle_num or (c_num == cycle_num and unlocked),
        })

    return {
        'cycle': cycle_num,
        'total_cycles': TOTAL_CYCLES,
        'points': points,
        'max_points': CYCLE_SIZE,
        'total_visits': total_visits,
        'unlocked': unlocked,
        'current_prize': cycle_info['prize'],
        'current_icon': cycle_info['icon'],
        'current_description': cycle_info['description'],
        'all_cycles': all_cycles,
    }


def get_reward_status(user):
    total_visits = user.rewards.count()
    data = calculate_cycle_data(total_visits)
    data['is_staff'] = bool(user.is_staff or user.is_superuser)
    data['registration_enabled'] = bool(user.registration_enabled)
    return data


def get_admin_user_data(user, rewards):
    total_visits = len(rewards)
    data = calculate_cycle_data(total_visits)
    return {
        'id': user.id,
        'email': user.email,
        'first_name': user.first_name,
        'phone_number': user.phone_number,
        'birth_date': user.birth_date,
        'created_at': user.created_at,
        'total_visits': total_visits,
        'cycle': data['cycle'],
        'total_cycles': TOTAL_CYCLES,
        'points': data['points'],
        'max_points': data['max_points'],
        'unlocked': data['unlocked'],
        'current_prize': data['current_prize'],
        'current_icon': data['current_icon'],
        'current_description': data['current_description'],
        'visited_today': any(r.date == date.today() for r in rewards),
        'registration_enabled': bool(user.registration_enabled),
    }
