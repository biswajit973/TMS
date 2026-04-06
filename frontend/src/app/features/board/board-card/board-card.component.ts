import { CommonModule } from '@angular/common';
import { Component, EventEmitter, Input, Output } from '@angular/core';

import { Task } from '../../../core/models/task.model';
import { AvatarComponent } from '../../../shared/components/avatar/avatar.component';
import { PriorityIconComponent } from '../../../shared/components/priority-icon/priority-icon.component';


@Component({
  selector: 'app-board-card',
  standalone: true,
  imports: [CommonModule, AvatarComponent, PriorityIconComponent],
  templateUrl: './board-card.component.html',
  styleUrl: './board-card.component.scss',
})
export class BoardCardComponent {
  @Input() task!: Task;
  @Output() selected = new EventEmitter<void>();
}

