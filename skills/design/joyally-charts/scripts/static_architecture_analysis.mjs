#!/usr/bin/env node
import { forwardDiagramCommand } from './forward-diagram-command.mjs';
export * from '../../joyally-diagrams/scripts/static_architecture_analysis.mjs';

forwardDiagramCommand(import.meta.url, 'static_architecture_analysis.mjs');
