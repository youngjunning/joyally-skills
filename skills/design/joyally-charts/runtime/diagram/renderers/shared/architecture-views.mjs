import { throwDiagnosticError } from './diagnostics.mjs';

const C4_CONTEXT = 'c4-system-context';

function diagnostic(code, message, collection, index, item, supportedFix) {
  return {
    code,
    severity: 'error',
    message,
    subject: {
      diagramType: 'architecture',
      profile: C4_CONTEXT,
      collection,
      index,
      ...(item?.id ? { id: item.id } : {}),
    },
    supportedFixes: [supportedFix],
  };
}

export function c4SystemContextDiagnostics(diagram) {
  const meta = diagram.meta || {};
  const components = diagram.components || [];
  const connections = diagram.connections || [];
  const diagnostics = [];
  const system = components.find((component) => component.id === meta.system_id);

  if (!meta.system_id || !system || system.c4_kind !== 'software-system') {
    diagnostics.push(diagnostic(
      'architecture/c4-system-scope',
      'A C4 system context diagram must identify one in-scope software system with meta.system_id.',
      'meta', -1, null,
      'set meta.system_id to the id of the in-scope software-system component',
    ));
  }
  if (meta.engineering_profile) {
    diagnostics.push(diagnostic(
      'architecture/c4-context-deployment-profile',
      'A C4 system context view cannot use a deployment engineering profile.',
      'meta', -1, null,
      'use a separate deployment diagram for infrastructure and ownership facts',
    ));
  }
  if (meta.legend?.entries && Object.keys(meta.legend.entries).length) {
    diagnostics.push(diagnostic(
      'architecture/c4-legend-override',
      'A C4 system context view uses person, in-scope system and neighbouring system legend entries, not generic architecture kind overrides.',
      'meta', -1, null,
      'remove meta.legend.entries; use the generated C4 type legend',
    ));
  }
  if (meta.legend?.mode === 'hidden') {
    diagnostics.push(diagnostic(
      'architecture/c4-legend-required',
      'A C4 system context view must show a legend explaining its element types.',
      'meta', -1, null,
      'remove meta.legend.mode: "hidden" so the generated C4 legend remains visible',
    ));
  }
  if ((diagram.boundaries || []).length) {
    diagnostics.push(diagnostic(
      'architecture/c4-context-boundaries',
      'A C4 system context view shows one system as a node, not nested infrastructure boundaries.',
      'boundaries', -1, null,
      'remove the boundaries or use a different architecture view',
    ));
  }

  components.forEach((component, index) => {
    if (!component.c4_kind) {
      diagnostics.push(diagnostic(
        'architecture/c4-element-kind',
        `C4 context element ${JSON.stringify(component.id)} needs a person or software-system kind.`,
        'components', index, component,
        `set /components/${index}/c4_kind to person or software-system`,
      ));
    }
    if (typeof component.sublabel !== 'string' || !component.sublabel.trim()) {
      diagnostics.push(diagnostic(
        'architecture/c4-element-description',
        `C4 context element ${JSON.stringify(component.id)} needs a short responsibility description in sublabel.`,
        'components', index, component,
        `set /components/${index}/sublabel to a concise, sourced description`,
      ));
    }
    if (component.tag) {
      diagnostics.push(diagnostic(
        'architecture/c4-element-tag',
        `C4 context element ${JSON.stringify(component.id)} cannot use tag; its C4 kind occupies that visible label.`,
        'components', index, component,
        `remove /components/${index}/tag or use a different architecture view`,
      ));
    }
    if (system && component.id !== system.id
        && !connections.some((connection) => connection.from === component.id && connection.to === system.id
          || connection.to === component.id && connection.from === system.id)) {
      diagnostics.push(diagnostic(
        'architecture/c4-direct-relationship',
        `C4 context element ${JSON.stringify(component.id)} has no direct relationship with the in-scope system.`,
        'components', index, component,
        `connect ${JSON.stringify(component.id)} directly to ${JSON.stringify(system.id)} or omit it from this view`,
      ));
    }
  });
  connections.forEach((connection, index) => {
    if (typeof connection.label === 'string' && connection.label.trim()) return;
    diagnostics.push(diagnostic(
      'architecture/c4-relationship-label',
      `C4 context relationship ${JSON.stringify(connection.id || `${connection.from}->${connection.to}`)} needs a directional label.`,
      'connections', index, connection,
      `set /connections/${index}/label to the relationship expressed from source to target`,
    ));
  });
  return diagnostics;
}

export function validateArchitectureView(diagramType, diagram) {
  if (diagramType !== 'architecture') return;
  const view = diagram.meta?.architecture_view;
  const hasC4Fields = Boolean(diagram.meta?.system_id)
    || (diagram.components || []).some((component) => component.c4_kind);
  if (!view && !hasC4Fields) return;
  const diagnostics = view === C4_CONTEXT
    ? c4SystemContextDiagnostics(diagram)
    : [diagnostic(
      'architecture/c4-view-required',
      'C4 fields require meta.architecture_view: "c4-system-context".',
      'meta', -1, null,
      'set the C4 view explicitly or remove the C4-specific fields',
    )];
  if (!diagnostics.length) return;
  throwDiagnosticError(
    `Architecture view ${JSON.stringify(view || 'unspecified')} failed:\n${diagnostics.map((entry) => `- ${entry.message}`).join('\n')}`,
    diagnostics,
  );
}
