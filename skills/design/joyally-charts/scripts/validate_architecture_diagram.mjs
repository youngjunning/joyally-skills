#!/usr/bin/env node
import { forwardDiagramCommand } from './forward-diagram-command.mjs';
export * from '../../joyally-diagrams/scripts/validate_architecture_diagram.mjs';

forwardDiagramCommand(import.meta.url, 'validate_architecture_diagram.mjs');
