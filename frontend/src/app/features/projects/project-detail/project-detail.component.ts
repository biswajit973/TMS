import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { ActivatedRoute, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';

import { ProjectWorkspaceService } from '../project-workspace.service';


@Component({
  selector: 'app-project-detail',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive, RouterOutlet],
  templateUrl: './project-detail.component.html',
  styleUrl: './project-detail.component.scss',
})
export class ProjectDetailComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly workspace = inject(ProjectWorkspaceService);

  readonly project = this.workspace.project;
  readonly projectId = Number(this.route.snapshot.paramMap.get('id'));

  constructor() {
    this.workspace.loadProject(this.projectId);
  }
}
