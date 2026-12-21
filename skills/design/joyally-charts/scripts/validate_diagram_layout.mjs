#!/usr/bin/env node
import { forwardDiagramCommand } from './forward-diagram-command.mjs';
export * from '../../joyally-diagrams/scripts/validate_diagram_layout.mjs';

forwardDiagramCommand(import.meta.url, 'validate_diagram_layout.mjs');
