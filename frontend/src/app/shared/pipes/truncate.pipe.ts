import { Pipe, PipeTransform } from '@angular/core';


@Pipe({
  name: 'truncate',
  standalone: true,
})
export class TruncatePipe implements PipeTransform {
  transform(value: string | null | undefined, limit = 80): string {
    if (!value || value.length <= limit) {
      return value ?? '';
    }
    return `${value.slice(0, limit).trimEnd()}...`;
  }
}

