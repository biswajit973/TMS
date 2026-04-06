import { CommonModule } from '@angular/common';
import { Component, EventEmitter, Input, OnChanges, Output, SimpleChanges, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';

import {
  Label,
  Sprint,
  TASK_STATUS_LABELS,
  TASK_PRIORITIES,
  TASK_STATUSES,
  Task,
  TaskPriority,
  TaskStatus,
  TaskUpsertPayload,
} from '../../../core/models/task.model';
import { User } from '../../../core/models/user.model';


@Component({
  selector: 'app-task-form',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  templateUrl: './task-form.component.html',
  styleUrl: './task-form.component.scss',
})
export class TaskFormComponent implements OnChanges {
  private readonly fb = inject(FormBuilder);

  @Input() task: Task | null = null;
  @Input() availableAssignees: User[] = [];
  @Input() availableLabels: Label[] = [];
  @Input() availableSprints: Sprint[] = [];
  @Input() submitLabel = 'Save';
  @Input() showCancel = true;
  @Input() showDefaultSubtasksToggle = false;
  @Output() saved = new EventEmitter<TaskUpsertPayload>();
  @Output() cancelled = new EventEmitter<void>();

  readonly statuses = TASK_STATUSES;
  readonly priorities = TASK_PRIORITIES;

  readonly form = this.fb.nonNullable.group({
    title: ['', [Validators.required]],
    description: [''],
    status: ['open' as TaskStatus],
    priority: ['medium' as TaskPriority],
    assignee_id: this.fb.control<number | null>(null),
    sprint_id: this.fb.control<number | null>(null),
    due_date: [''],
    estimated_hours: [0],
    logged_hours: [0],
    label_ids: this.fb.nonNullable.control<number[]>([]),
    create_default_subtasks: [true],
  });

  ngOnChanges(changes: SimpleChanges): void {
    if (changes['task']?.currentValue) {
      const task = changes['task'].currentValue as Task;
      this.form.patchValue({
        title: task.title,
        description: task.description ?? '',
        status: task.status,
        priority: task.priority,
        assignee_id: task.assignee?.id ?? null,
        sprint_id: task.sprint?.id ?? null,
        due_date: task.due_date ?? '',
        estimated_hours: task.estimated_hours ?? 0,
        logged_hours: task.logged_hours ?? 0,
        label_ids: task.labels.map((label) => label.id),
        create_default_subtasks: false,
      });
    }
  }

  isLabelSelected(labelId: number): boolean {
    return this.form.controls.label_ids.value.includes(labelId);
  }

  toggleLabel(labelId: number, checked: boolean): void {
    const current = this.form.controls.label_ids.value;
    const next = checked ? [...current, labelId] : current.filter((id) => id !== labelId);
    this.form.controls.label_ids.setValue([...new Set(next)]);
  }

  statusLabel(status: TaskStatus): string {
    return TASK_STATUS_LABELS[status];
  }

  priorityLabel(priority: TaskPriority): string {
    return priority.charAt(0).toUpperCase() + priority.slice(1);
  }

  assigneeLabel(user: User): string {
    return [user.first_name, user.last_name].filter(Boolean).join(' ').trim() || user.username;
  }

  submit(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }
    const rawValue = this.form.getRawValue();
    this.saved.emit({
      title: rawValue.title,
      description: rawValue.description || null,
      status: rawValue.status as TaskStatus,
      priority: rawValue.priority as TaskPriority,
      assignee_id: rawValue.assignee_id,
      sprint_id: rawValue.sprint_id,
      due_date: rawValue.due_date || null,
      estimated_hours: Number(rawValue.estimated_hours || 0),
      logged_hours: Number(rawValue.logged_hours || 0),
      label_ids: rawValue.label_ids,
      create_default_subtasks: this.showDefaultSubtasksToggle && !this.task ? rawValue.create_default_subtasks : false,
    });
  }
}
