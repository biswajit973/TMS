import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';


@Component({
  selector: 'app-help',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './help.component.html',
  styleUrl: './help.component.scss',
})
export class HelpComponent {
  readonly statusGuide = [
    {
      title: 'Open',
      description: 'Work is ready to start and still needs active ownership.',
    },
    {
      title: 'In Progress',
      description: 'Someone is working on the task right now.',
    },
    {
      title: 'Blocked',
      description: 'The task cannot move until a dependency, review, or decision is cleared.',
    },
    {
      title: 'Resolved',
      description: 'The task is complete and ready to stay closed unless new work appears.',
    },
  ];

  readonly workingTips = [
    'Create work from the project board or task list so it lands in the right project.',
    'Use a parent ticket for a feature or bug and keep the common delivery steps in subtasks.',
    'Keep estimated hours realistic and update logged hours as work moves forward.',
    'Use Board for daily movement and Tasks for search, sorting, and detailed review.',
    'Leave comments on the task instead of sending updates in chat so the history stays together.',
  ];
}
