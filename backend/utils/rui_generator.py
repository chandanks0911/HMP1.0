def generate_rui(db, room_no: str) -> str:
    from models import Resident, HostelRoom

    # Get the bed capacity of the room
    room = db.query(HostelRoom).filter_by(room_no=room_no).first()
    if not room:
        raise ValueError(f"Room {room_no} not found.")

    capacity = room.bed_capacity

    # Fetch all current ruis in that room
    ruis = db.query(Resident.rui).filter_by(room_no=room_no).all()
    existing_numbers = sorted([
        int(rui[0].split('_')[1])
        for rui in ruis if rui[0].startswith(f"{room_no}_")
    ])

    # Find the first available slot
    for i in range(1, capacity + 1):
        if i not in existing_numbers:
            return f"{room_no}_{i}"

    raise ValueError(f"Room {room_no} is full.")
