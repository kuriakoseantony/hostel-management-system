from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import role_required

from .forms import HostelForm, BlockForm, RoomForm, BedForm
from .models import Hostel, Block, Room, Bed


@role_required('admin')
def hostel_list(request):
    hostels = Hostel.objects.select_related('warden')
    return render(request, 'hostels/hostel_list.html', {'hostels': hostels})


@role_required('admin')
def add_hostel(request):
    if request.method == 'POST':
        form = HostelForm(request.POST)
        if form.is_valid():
            hostel = form.save()
            if hostel.warden:
                hostel.warden.hostel = hostel
                hostel.warden.save(update_fields=['hostel'])
            messages.success(request, f'{hostel.name} created.')
            return redirect('hostels:hostel_list')
    else:
        form = HostelForm()
    return render(request, 'hostels/hostel_form.html', {'form': form, 'title': 'Add Hostel'})


@role_required('admin')
def edit_hostel(request, hostel_id):
    hostel = get_object_or_404(Hostel, id=hostel_id)
    if request.method == 'POST':
        form = HostelForm(request.POST, instance=hostel)
        if form.is_valid():
            hostel = form.save()
            if hostel.warden:
                hostel.warden.hostel = hostel
                hostel.warden.save(update_fields=['hostel'])
            messages.success(request, f'{hostel.name} updated.')
            return redirect('hostels:hostel_list')
    else:
        form = HostelForm(instance=hostel)
    return render(request, 'hostels/hostel_form.html', {'form': form, 'title': f'Edit {hostel.name}'})


@role_required('admin')
def block_list(request, hostel_id):
    hostel = get_object_or_404(Hostel, id=hostel_id)
    blocks = hostel.blocks.select_related('caretaker')
    return render(request, 'hostels/block_list.html', {'hostel': hostel, 'blocks': blocks})


@role_required('admin')
def add_block(request, hostel_id):
    hostel = get_object_or_404(Hostel, id=hostel_id)
    if request.method == 'POST':
        form = BlockForm(request.POST)
        if form.is_valid():
            block = form.save(commit=False)
            block.hostel = hostel
            block.save()
            if block.caretaker:
                block.caretaker.hostel = hostel
                block.caretaker.block = block
                block.caretaker.save(update_fields=['hostel', 'block'])
            messages.success(request, f'{block} created.')
            return redirect('hostels:block_list', hostel_id=hostel.id)
    else:
        form = BlockForm()
    return render(request, 'hostels/block_form.html', {'form': form, 'hostel': hostel, 'title': 'Add Block'})


@role_required('admin')
def room_list(request, block_id):
    block = get_object_or_404(Block, id=block_id)
    rooms = block.rooms.all()
    return render(request, 'hostels/room_list.html', {'hostel_block': block, 'rooms': rooms})


@role_required('admin')
def add_room(request, block_id):
    block = get_object_or_404(Block, id=block_id)
    if request.method == 'POST':
        form = RoomForm(request.POST)
        if form.is_valid():
            room = form.save(commit=False)
            room.block = block
            room.save()
            messages.success(request, f'{room} created.')
            return redirect('hostels:room_list', block_id=block.id)
    else:
        form = RoomForm()
    return render(request, 'hostels/room_form.html', {'form': form, 'hostel_block': block, 'title': 'Add Room'})


@role_required('admin')
def bed_list(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    beds = room.beds.all()
    return render(request, 'hostels/bed_list.html', {'room': room, 'beds': beds})


@role_required('admin')
def add_bed(request, room_id):
    room = get_object_or_404(Room, id=room_id)

    if room.beds.count() >= room.capacity:
        messages.error(
            request,
            f'{room} already has {room.capacity} bed(s), which is its capacity. '
            f'Increase the room capacity first.',
        )
        return redirect('hostels:bed_list', room_id=room.id)

    if request.method == 'POST':
        form = BedForm(request.POST)
        ...
    if request.method == 'POST':
        form = BedForm(request.POST)
        if form.is_valid():
            bed = form.save(commit=False)
            bed.room = room
            bed.save()
            messages.success(request, f'{bed} created.')
            return redirect('hostels:bed_list', room_id=room.id)
    else:
        form = BedForm()
    return render(request, 'hostels/bed_form.html', {'form': form, 'room': room, 'title': 'Add Bed'})
