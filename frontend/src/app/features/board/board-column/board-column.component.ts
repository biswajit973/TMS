import { CommonModule } from '@angular/common';
import { CdkDragDrop, DragDropModule } from '@angular/cdk/drag-drop';
import { Component, EventEmitter, Input, Output } from '@angular/core';

import { Task, TaskStatus } from '../../../core/models/task.model';
import { BoardCardComponent } from '../board-card/board-card.component';


@Component({
  selector: 'app-board-column',
  standalone: true,
  imports: [CommonModule, DragDropModule, BoardCardComponent],
  templateUrl: './board-column.component.html',
  styleUrl: './board-column.component.scss',
})
export class BoardColumnComponent {
  @Input() title = '';
  @Input() status!: TaskStatus;
  @Input() tasks: Task[] = [];
  @Input() connectedTo: string[] = [];
  @Output() taskDropped = new EventEmitter<CdkDragDrop<Task[]>>();
  @Output() taskSelected = new EventEmitter<Task>();
}

