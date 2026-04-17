import { useState, useEffect, useMemo } from 'react';

/**
 * FileTree — panel trái: hiển thị cấu trúc thư mục core/
 */
export default function FileTree({ onFileSelect, activeFile, style }) {
  const [tree, setTree] = useState([]);
  const [expanded, setExpanded] = useState(new Set(['core']));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('/api/files')
      .then((r) => r.json())
      .then((data) => {
        setTree(data.tree || []);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, []);

  const toggleDir = (path) => {
    setExpanded((prev) => {
      const next = new Set(prev);
      next.has(path) ? next.delete(path) : next.add(path);
      return next;
    });
  };

  const getIcon = (node) => {
    if (node.type === 'directory') {
      return expanded.has(node.path) ? '📂' : '📁';
    }
    const ext = node.name.split('.').pop();
    const icons = { py: '🐍', js: '🟨', json: '📋', html: '🌐', css: '🎨', md: '📝' };
    return icons[ext] || '📄';
  };

  const renderNode = (node, depth = 0) => {
    const isDir = node.type === 'directory';
    const isExpanded = expanded.has(node.path);
    const isActive = activeFile === node.path;

    return (
      <div key={node.path}>
        <div
          className={`tree-item ${isDir ? 'directory' : ''} ${isActive ? 'active' : ''}`}
          style={{ paddingLeft: `${14 + depth * 16}px` }}
          onClick={() => {
            if (isDir) {
              toggleDir(node.path);
            } else {
              onFileSelect(node.path, node.name);
            }
          }}
        >
          <span className="tree-icon">{getIcon(node)}</span>
          <span>{node.name}</span>
        </div>
        {isDir && isExpanded && node.children && (
          <div className="tree-children">
            {node.children.map((child) => renderNode(child, depth + 1))}
          </div>
        )}
      </div>
    );
  };

  if (loading) {
    return (
      <div className="panel-sidebar" style={style}>
        <div className="panel-header">Explorer</div>
        <div className="file-tree">
          <div className="tree-item loading" style={{ justifyContent: 'center' }}>
            Loading...
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="panel-sidebar" style={style}>
      <div className="panel-header">Explorer</div>
      <div className="file-tree">
        {tree.map((node) => renderNode(node))}
      </div>
    </div>
  );
}
