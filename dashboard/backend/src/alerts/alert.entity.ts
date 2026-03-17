import { Entity, PrimaryGeneratedColumn, Column, CreateDateColumn } from 'typeorm';

@Entity('alerts')
export class Alert {
  @PrimaryGeneratedColumn()
  id: number;

  @Column()
  label: string;           // NORMAL | FDI_ATTACK | DOS_ATTACK | ...

  @Column()
  severity: string;        // INFO | MEDIUM | HIGH | CRITICAL

  @Column('float', { nullable: true })
  confidence: number;

  @Column({ nullable: true })
  sourceIp: string;

  @Column({ nullable: true })
  protocol: string;        // modbus | dnp3 | iec104

  @Column({ nullable: true })
  substationId: string;

  @Column({ default: false })
  acknowledged: boolean;

  @Column('json', { nullable: true })
  rawFeatures: Record<string, number>;

  @CreateDateColumn()
  detectedAt: Date;
}
