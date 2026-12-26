from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import role_required
from hostels.models import Block

from .forms import InventoryItemForm
from .models import InventoryItem


@role_required('caretaker')
def inventory_list(request):
    managed_blocks = Block.objects.filter(caretaker=request.user)
    items = InventoryItem.objects.filter(block__in=managed_blocks)
    return render(request, 'inventory/inventory_list.html', {'items': items})


@role_required('caretaker')
def add_item(request):
    managed_blocks = Block.objects.filter(caretaker=request.user)
    if request.method == 'POST':
        form = InventoryItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.block = managed_blocks.first()
            item.save()
            messages.success(request, 'Item added to inventory.')
            return redirect('inventory:inventory_list')
    else:
        form = InventoryItemForm()
    return render(request, 'inventory/add_item.html', {'form': form})


@role_required('caretaker')
def update_quantity(request, item_id):
    managed_blocks = Block.objects.filter(caretaker=request.user)
    item = get_object_or_404(InventoryItem, id=item_id, block__in=managed_blocks)
    if request.method == 'POST':
        try:
            new_quantity = int(request.POST.get('quantity', item.quantity))
            item.quantity = max(new_quantity, 0)
            item.save(update_fields=['quantity'])
            messages.success(request, f'{item.name} updated to {item.quantity} in stock.')
        except ValueError:
            messages.error(request, 'Enter a valid quantity.')
    return redirect('inventory:inventory_list')
