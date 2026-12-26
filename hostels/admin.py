from django.contrib import admin

from .models import Hostel, Block, Room, Bed


class BlockInline(admin.TabularInline):
    model = Block
    extra = 1


@admin.register(Hostel)
class HostelAdmin(admin.ModelAdmin):
    list_display = ('name', 'warden', 'created_at')
    inlines = [BlockInline]


class RoomInline(admin.TabularInline):
    model = Room
    extra = 1


@admin.register(Block)
class BlockAdmin(admin.ModelAdmin):
    list_display = ('name', 'hostel', 'caretaker')
    list_filter = ('hostel',)
    inlines = [RoomInline]


class BedInline(admin.TabularInline):
    model = Bed
    extra = 1


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('room_number', 'block', 'capacity', 'occupied_bed_count', 'is_full')
    list_filter = ('block__hostel', 'block')
    inlines = [BedInline]


@admin.register(Bed)
class BedAdmin(admin.ModelAdmin):
    list_display = ('bed_number', 'room', 'status')
    list_filter = ('status', 'room__block__hostel')
