import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { Alert } from './alert.entity';

export interface AlertFilter {
  severity?: string;
  label?: string;
  acknowledged?: boolean;
  limit?: number;
}

@Injectable()
export class AlertsService {
  constructor(
    @InjectRepository(Alert)
    private repo: Repository<Alert>,
  ) {}

  async findAll(filter: AlertFilter = {}): Promise<Alert[]> {
    const query = this.repo.createQueryBuilder('alert');

    if (filter.severity)      query.andWhere('alert.severity = :severity', { severity: filter.severity });
    if (filter.label)         query.andWhere('alert.label = :label', { label: filter.label });
    if (filter.acknowledged !== undefined)
      query.andWhere('alert.acknowledged = :ack', { ack: filter.acknowledged });

    query.orderBy('alert.detectedAt', 'DESC').limit(filter.limit ?? 100);
    return query.getMany();
  }

  async create(data: Partial<Alert>): Promise<Alert> {
    const alert = this.repo.create(data);
    return this.repo.save(alert);
  }

  async acknowledge(id: number): Promise<Alert> {
    await this.repo.update(id, { acknowledged: true });
    return this.repo.findOneByOrFail({ id });
  }

  async getStats(): Promise<Record<string, number>> {
    const result = await this.repo
      .createQueryBuilder('alert')
      .select('alert.severity', 'severity')
      .addSelect('COUNT(*)', 'count')
      .groupBy('alert.severity')
      .getRawMany();

    return Object.fromEntries(result.map(r => [r.severity, parseInt(r.count)]));
  }

  async getRecentTimeline(hours: number = 24): Promise<any[]> {
    const since = new Date(Date.now() - hours * 3600 * 1000);
    return this.repo
      .createQueryBuilder('alert')
      .select("date_trunc('hour', alert.detectedAt)", 'hour')
      .addSelect('COUNT(*)', 'count')
      .addSelect('alert.label', 'label')
      .where('alert.detectedAt >= :since', { since })
      .groupBy("date_trunc('hour', alert.detectedAt), alert.label")
      .orderBy('hour', 'ASC')
      .getRawMany();
  }
}
