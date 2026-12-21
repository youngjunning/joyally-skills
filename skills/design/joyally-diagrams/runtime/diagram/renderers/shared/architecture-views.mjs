import { throwDiagnosticError } from './diagnostics.mjs';

const C4_CONTEXT = 'c4-system-context';
const C4_CONTAINER = 'c4-container';

function diagnostic(code, message, collection, index, item, supportedFix, profile = C4_CONTEXT) {
  return {
    code,
    severity: 'error',
    message,
    subject: {
      diagramType: 'architecture',
      profile,
      collection,
      index,
      ...(item?.id ? { id: item.id } : {}),
    },
    supportedFixes: [supportedFix],
  };
}

function containerDiagnostic(code, message, collection, index, item, supportedFix) {
  return diagnostic(code, message, collection, index, item, supportedFix, C4_CONTAINER);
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
    if (!['person', 'software-system'].includes(component.c4_kind)) {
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
    if (component.c4_role || component.technology) {
      diagnostics.push(diagnostic(
        'architecture/c4-context-container-fields',
        `C4 context element ${JSON.stringify(component.id)} cannot carry container role or technology.`,
        'components', index, component,
        'remove c4_role and technology, or use the c4-container view',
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
    if (connection.technology) {
      diagnostics.push(diagnostic(
        'architecture/c4-context-relationship-technology',
        'C4 context relationships cannot carry container communication technology.',
        'connections', index, connection,
        'remove technology or use the c4-container view',
      ));
    }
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

export function c4ContainerDiagnostics(diagram) {
  const meta = diagram.meta || {};
  const components = diagram.components || [];
  const connections = diagram.connections || [];
  const boundaries = diagram.boundaries || [];
  const diagnostics = [];
  const scope = boundaries.find((boundary) => boundary.id === meta.system_id);
  const onlyBoundary = boundaries.length === 1 ? boundaries[0] : null;
  const containers = components.filter((component) => component.c4_kind === 'container');
  const containerIds = new Set(containers.map((component) => component.id));

  if (!meta.system_id || boundaries.length !== 1 || scope?.kind !== 'software-system') {
    diagnostics.push(containerDiagnostic(
      'architecture/c4-container-scope',
      'A C4 container diagram needs exactly one software-system boundary identified by meta.system_id.',
      'meta', -1, null,
      'add one boundary with kind software-system and id matching meta.system_id',
    ));
  }
  if (meta.engineering_profile) {
    diagnostics.push(containerDiagnostic(
      'architecture/c4-container-deployment-profile',
      'A C4 container view cannot use a deployment engineering profile.',
      'meta', -1, null,
      'use a separate deployment diagram for infrastructure facts',
    ));
  }
  if (meta.legend?.mode === 'hidden' || meta.legend?.entries && Object.keys(meta.legend.entries).length) {
    diagnostics.push(containerDiagnostic(
      'architecture/c4-container-legend',
      'A C4 container view requires its generated type legend without generic overrides.',
      'meta', -1, null,
      'remove legend.mode hidden and legend.entries',
    ));
  }
  if (!containers.length) {
    diagnostics.push(containerDiagnostic(
      'architecture/c4-container-missing',
      'A C4 container view needs at least one application or data-store container.',
      'components', -1, null,
      'add an in-scope component with c4_kind container',
    ));
  }
  if (onlyBoundary) {
    const wrapped = onlyBoundary.wraps || [];
    if (wrapped.length !== containerIds.size || new Set(wrapped).size !== containerIds.size
        || wrapped.some((id) => !containerIds.has(id))) {
      diagnostics.push(containerDiagnostic(
        'architecture/c4-container-membership',
        'The software-system boundary must wrap every in-scope container exactly once and no outside element.',
        'boundaries', 0, onlyBoundary,
        'set boundary.wraps to the IDs of all and only c4_kind container components',
      ));
    }
  }

  components.forEach((component, index) => {
    if (!['container', 'person', 'software-system'].includes(component.c4_kind)) {
      diagnostics.push(containerDiagnostic(
        'architecture/c4-container-element-kind',
        `C4 container element ${JSON.stringify(component.id)} needs a container, person or software-system kind.`,
        'components', index, component,
        'set c4_kind to container, person or software-system',
      ));
    }
    if (typeof component.sublabel !== 'string' || !component.sublabel.trim()) {
      diagnostics.push(containerDiagnostic(
        'architecture/c4-container-description',
        `C4 container element ${JSON.stringify(component.id)} needs a short responsibility description.`,
        'components', index, component,
        'set sublabel to a concise responsibility',
      ));
    }
    if (component.tag) {
      diagnostics.push(containerDiagnostic(
        'architecture/c4-container-tag',
        `C4 container element ${JSON.stringify(component.id)} cannot use tag; type and technology occupy that space.`,
        'components', index, component,
        'remove tag',
      ));
    }
    if (component.c4_kind === 'container') {
      if (!component.c4_role || (component.c4_role === 'data-store') !== (component.type === 'database')) {
        diagnostics.push(containerDiagnostic(
          'architecture/c4-container-role',
          `C4 container ${JSON.stringify(component.id)} needs an application or data-store role consistent with its visual type.`,
          'components', index, component,
          'set c4_role to data-store with type database, or application with a non-database type',
        ));
      }
      if (typeof component.technology !== 'string' || !component.technology.trim()) {
        diagnostics.push(containerDiagnostic(
          'architecture/c4-container-technology',
          `C4 container ${JSON.stringify(component.id)} needs an explicit technology.`,
          'components', index, component,
          'set technology to the application runtime or data-store technology',
        ));
      }
      if (!Array.isArray(component.size) || component.size[1] < 100) {
        diagnostics.push(containerDiagnostic(
          'architecture/c4-container-card-height',
          `C4 container ${JSON.stringify(component.id)} needs at least 100px height for its name, responsibility, type and technology.`,
          'components', index, component,
          'set size to a height of at least 100px',
        ));
      }
    } else {
      if (component.c4_role || component.technology) {
        diagnostics.push(containerDiagnostic(
          'architecture/c4-container-outside-fields',
          `Outside element ${JSON.stringify(component.id)} cannot carry in-scope container role or technology.`,
          'components', index, component,
          'remove c4_role and technology from this outside element',
        ));
      }
      if (!connections.some((connection) => containerIds.has(connection.from) && connection.to === component.id
          || connection.from === component.id && containerIds.has(connection.to))) {
        diagnostics.push(containerDiagnostic(
          'architecture/c4-container-direct-relationship',
          `Outside element ${JSON.stringify(component.id)} must connect directly to an in-scope container.`,
          'components', index, component,
          'connect the outside element directly to a container or remove it',
        ));
      }
    }
  });
  connections.forEach((connection, index) => {
    const fromContainer = containerIds.has(connection.from);
    const toContainer = containerIds.has(connection.to);
    if (typeof connection.label !== 'string' || !connection.label.trim()) {
      diagnostics.push(containerDiagnostic(
        'architecture/c4-container-relationship-label',
        'Every C4 container relationship needs a directional label.',
        'connections', index, connection,
        'set label to a verb phrase following the arrow direction',
      ));
    }
    if (!fromContainer && !toContainer) {
      diagnostics.push(containerDiagnostic(
        'architecture/c4-container-outside-relationship',
        'A C4 container view only shows relationships involving an in-scope container.',
        'connections', index, connection,
        'omit outside-to-outside relationships or use another view',
      ));
    }
    if (fromContainer && toContainer
        && (typeof connection.technology !== 'string' || !connection.technology.trim())) {
      diagnostics.push(containerDiagnostic(
        'architecture/c4-container-relationship-technology',
        'Communication between containers needs an explicit technology or protocol.',
        'connections', index, connection,
        'set technology to the communication protocol or mechanism',
      ));
    }
  });
  return diagnostics;
}

export function validateArchitectureView(diagramType, diagram) {
  if (diagramType !== 'architecture') return;
  const view = diagram.meta?.architecture_view;
  const hasC4Fields = Boolean(diagram.meta?.system_id)
    || (diagram.components || []).some((component) => component.c4_kind || component.c4_role || component.technology)
    || (diagram.boundaries || []).some((boundary) => boundary.kind === 'software-system')
    || (diagram.connections || []).some((connection) => connection.technology);
  if (!view && !hasC4Fields) return;
  const diagnostics = view === C4_CONTEXT
    ? c4SystemContextDiagnostics(diagram)
    : view === C4_CONTAINER
      ? c4ContainerDiagnostics(diagram)
    : [diagnostic(
      'architecture/c4-view-required',
      'C4 fields require meta.architecture_view: "c4-system-context" or "c4-container".',
      'meta', -1, null,
      'set the matching C4 view explicitly or remove the C4-specific fields',
    )];
  if (!diagnostics.length) return;
  throwDiagnosticError(
    `Architecture view ${JSON.stringify(view || 'unspecified')} failed:\n${diagnostics.map((entry) => `- ${entry.message}`).join('\n')}`,
    diagnostics,
  );
}
