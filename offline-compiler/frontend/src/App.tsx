import { useState, useEffect } from 'react';
import { Tabs, Button, Select, Space, message, Card, Radio, List, Spin, Alert } from 'antd';
import Editor from '@monaco-editor/react';
import { DiffEditor } from '@monaco-editor/react';
import axios from 'axios';
import './App.css';

const { TabPane } = Tabs;
const { Option } = Select;

const API_BASE = '/api';

// 默认 C 代码
const defaultCCode = `// C 代码示例
int calculate(int x) {
    int a = x + 1;
    int b = x + 2;
    
    if (x == 0) {
        return a;
    } else {
        return b;
    }
}`;

// IR 示例数据（直接使用 LLVM IR）
const IR_EXAMPLES: Record<string, { name: string; description: string; ir: string }> = {
  SimplifyCFG: {
    name: 'SimplifyCFG - 控制流简化',
    description: '包含不可达基本块的示例，SimplifyCFG 会删除不可达块并合并连续块',
    ir: `; SimplifyCFG Pass 示例 - 包含不可达基本块
define i32 @simplify_cfg_example(i32 %x) {
entry:
  %cmp = icmp eq i32 %x, 0
  br i1 %cmp, label %then, label %else

then:
  br label %exit

else:
  br label %exit

exit:
  %result = phi i32 [ 1, %then ], [ 2, %else ]
  ret i32 %result

unreachable_block:
  ; 这个基本块没有任何前驱，是不可达的
  %dead = add i32 100, 200
  ret i32 %dead
}`
  },
  EarlyCSE: {
    name: 'EarlyCSE - 公共子表达式消除',
    description: '包含重复计算的示例，EarlyCSE 会消除冗余计算',
    ir: `; EarlyCSE Pass 示例 - 重复计算
define i32 @early_cse_example(i32 %x, i32 %y) {
entry:
  %a = mul i32 %x, %y
  %b = add i32 %a, 10
  ; 下面是重复的计算
  %c = mul i32 %x, %y
  %d = add i32 %c, 10
  %result = add i32 %b, %d
  ret i32 %result
}`
  },
  InstCombine: {
    name: 'InstCombine - 指令合并',
    description: '包含可优化的指令，InstCombine 会合并简化',
    ir: `; InstCombine Pass 示例
define i32 @inst_combine_example(i32 %x) {
entry:
  %a = add i32 %x, 0
  %b = mul i32 %x, 1
  %c = mul i32 %x, 2
  %d = udiv i32 %x, 2
  %e = and i32 %x, %x
  %result = add i32 %a, %b
  ret i32 %result
}`
  },
  Mem2Reg: {
    name: 'Mem2Reg - 内存转寄存器',
    description: '包含 alloca/load/store 的示例，Mem2Reg 会转换为 SSA 形式',
    ir: `; Mem2Reg Pass 示例 - 内存模式
define i32 @mem2reg_example(i32 %x) {
entry:
  %a = alloca i32
  %b = alloca i32
  store i32 %x, i32* %a
  %0 = load i32, i32* %a
  %add = add i32 %0, 1
  store i32 %add, i32* %b
  %1 = load i32, i32* %b
  ret i32 %1
}`
  },
  LoopUnroll: {
    name: 'LoopUnroll - 循环展开',
    description: '小循环示例（纯 SSA 形式），LoopUnroll 会完全展开循环',
    ir: `; LoopUnroll Pass 示例 - 纯 SSA 形式
define i32 @loop_unroll_example() {
entry:
  br label %loop

loop:
  %i = phi i32 [ 0, %entry ], [ %i.next, %body ]
  %sum = phi i32 [ 0, %entry ], [ %add, %body ]
  %cond = icmp slt i32 %i, 4
  br i1 %cond, label %body, label %exit

body:
  %add = add i32 %sum, %i
  %i.next = add i32 %i, 1
  br label %loop

exit:
  ret i32 %sum
}`
  },
  LICM: {
    name: 'LICM - 循环不变代码移动',
    description: '纯 SSA 形式，LICM 会将循环不变计算移出循环',
    ir: `; LICM Pass 示例 - 循环不变计算
define i32 @licm_example(i32 %n) {
entry:
  br label %loop

loop:
  %i = phi i32 [ 0, %entry ], [ %i.next, %body ]
  %sum = phi i32 [ 0, %entry ], [ %add, %body ]
  %cond = icmp slt i32 %i, %n
  br i1 %cond, label %body, label %exit

body:
  %scale = mul i32 10, 2
  %add = add i32 %sum, %scale
  %i.next = add i32 %i, 1
  br label %loop

exit:
  ret i32 %sum
}`
  },
  GVN: {
    name: 'GVN - 全局值编号',
    description: '跨基本块的冗余计算，GVN 会全局识别并消除',
    ir: `; GVN Pass 示例 - 跨基本块冗余
define i32 @gvn_example(i32 %x, i32 %y, i1 %cond) {
entry:
  %mul = mul i32 %x, %y
  br i1 %cond, label %then, label %else

then:
  br label %merge

else:
  %mul2 = mul i32 %x, %y
  br label %merge

merge:
  %result = phi i32 [ %mul, %then ], [ %mul2, %else ]
  ret i32 %result
}`
  }
};

interface CompileResult {
  success: boolean;
  output: string | null;
  error: string | null;
}

interface PassInfo {
  name: string;
}

function App() {
  const [loading, setLoading] = useState(false);
  const [sourceCode, setSourceCode] = useState<string>(defaultCCode);
  const [irCode, setIrCode] = useState<string>('');
  const [machineCode, setMachineCode] = useState<string>('');
  const [optLevel, setOptLevel] = useState<string>('O2');
  const [compilationPasses, setComplicationPasses] = useState<PassInfo[]>([]);
  const [phases, setPhases] = useState<string[]>([]);
  const [selectedPass, setSelectedPass] = useState<string>('');
  const [passResult, setPassResult] = useState<{ before: string; after: string; error?: string } | null>(null);
  const [runningPass, setRunningPass] = useState(false);
  const [loadingPasses, setLoadingPasses] = useState(false);

  const fetchCompilationPasses = async (level: string) => {
    setLoadingPasses(true);
    try {
      const response = await axios.post(`${API_BASE}/compilation/passes`, {
        optimize_level: level,
      });
      setComplicationPasses(response.data.passes.map((name: string) => ({ name })));
      setPhases(response.data.phases);
    } catch (error: any) {
      console.error('Failed to fetch passes:', error);
    } finally {
      setLoadingPasses(false);
    }
  };

  useEffect(() => {
    fetchCompilationPasses('O2');
  }, []);

  const handleCompileToIR = async () => {
    if (!sourceCode.trim()) {
      message.warning('请输入源代码');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post<CompileResult>(`${API_BASE}/compile/ir`, {
        source_code: sourceCode,
        optimize: optLevel !== 'O0',
      });

      if (response.data.success) {
        setIrCode(response.data.output || '');
        message.success('编译成功');
        setPassResult(null);
      } else {
        message.error(response.data.error || '编译失败');
        setIrCode('');
      }
    } catch (error: any) {
      message.error(`编译失败：${error.message}`);
      setIrCode('');
    } finally {
      setLoading(false);
    }
  };

  const handleCompileToBinary = async () => {
    if (!sourceCode.trim()) {
      message.warning('请输入源代码');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post<CompileResult>(`${API_BASE}/compile/binary`, {
        source_code: sourceCode,
        optimize: optLevel !== 'O0',
      });

      if (response.data.success) {
        setMachineCode(response.data.output || '');
        message.success('编译成功');
      } else {
        message.error(response.data.error || '编译失败');
        setMachineCode('');
      }
    } catch (error: any) {
      message.error(`编译失败：${error.message}`);
      setMachineCode('');
    } finally {
      setLoading(false);
    }
  };

  const handleRunPass = async () => {
    if (!irCode) {
      message.warning('请先编译代码生成 IR');
      return;
    }
    if (!selectedPass) {
      message.warning('请选择一个 Pass');
      return;
    }

    setRunningPass(true);
    try {
      const response = await axios.post(`${API_BASE}/pass/run`, {
        ir_code: irCode,
        pass_name: selectedPass,
      });

      if (response.data.success) {
        setPassResult({
          before: response.data.before || irCode,
          after: response.data.after || '',
          error: response.data.error || undefined,
        });
        message.success(`Pass "${selectedPass}" 执行成功`);
      } else {
        message.error(response.data.error || 'Pass 执行失败');
        setPassResult({
          before: irCode,
          after: response.data.after || '',
          error: response.data.error,
        });
      }
    } catch (error: any) {
      message.error(`Pass 执行失败：${error.message}`);
    } finally {
      setRunningPass(false);
    }
  };

  const handleOptLevelChange = (value: string) => {
    setOptLevel(value);
    fetchCompilationPasses(value);
  };

  return (
    <div className="app-container">
      <div className="header">
        <h1>C/C++ 离线编译器</h1>
        <p>编译到 LLVM IR / 机器码 | 查看编译 Pass | IR 对比可视化</p>
      </div>

      <Tabs defaultActiveKey="editor" type="card">
        <TabPane tab="源代码编辑" key="editor">
            <Card className="editor-card">
              <div className="toolbar">
                <Space wrap>
                  <span><strong>优化级别：</strong></span>
                  <Radio.Group 
                    value={optLevel} 
                    onChange={(e) => {
                      const value = e.target.value;
                      setOptLevel(value);
                      handleOptLevelChange(value);
                    }}
                    size="small"
                  >
                    <Radio value="O0">O0 无优化</Radio>
                    <Radio value="O1">O1 基本</Radio>
                    <Radio value="O2">O2 标准</Radio>
                    <Radio value="O3">O3 激进</Radio>
                  </Radio.Group>
                  <div style={{ marginLeft: 'auto' }}>
                    <Button type="primary" onClick={handleCompileToIR} loading={loading} size="large">
                      编译到 LLVM IR
                    </Button>
                    <Button type="primary" onClick={handleCompileToBinary} loading={loading} size="large" style={{ marginLeft: 8 }}>
                      编译到机器码
                    </Button>
                  </div>
                </Space>
              </div>
              
              <Alert
                message="💡 查看 Pass 优化效果的最佳方式"
                description="clang -O0 从 C 代码生成的 IR 包含大量 alloca 指令，某些 Pass（如 SimplifyCFG）效果不明显。推荐使用'Pass 对比'页的纯 IR 示例，或切换到'示例代码'页加载预设示例。"
                type="info"
                showIcon
                style={{ marginBottom: 16 }}
              />
              
              <div className="editor-wrapper">
                <Editor
                  height="50vh"
                  language="c"
                  value={sourceCode}
                  onChange={(value) => setSourceCode(value || '')}
                  theme="vs-dark"
                  options={{
                    minimap: { enabled: false },
                    fontSize: 14,
                    automaticLayout: true,
                  }}
                />
              </div>
              
              <div className="toolbar" style={{ marginTop: '16px' }}>
                <Space direction="vertical" style={{ width: '100%' }}>
                  <Alert
                    showIcon
                    icon={optLevel === 'O0' ? <span>✅</span> : <span>⚡</span>}
                    type={optLevel === 'O0' ? "success" : "info"}
                    message={
                      optLevel === 'O0' 
                        ? "✓ 无优化模式 - 推荐用于 Pass 对比" 
                        : `⚡ 优化模式 (${optLevel}) - 查看最终优化结果`
                    }
                    description={
                      optLevel === 'O0'
                        ? "可以查看每个 Pass 的独立优化效果"
                        : "代码已优化，Pass 效果可能不明显"
                    }
                  />
                </Space>
              </div>
            </Card>
        </TabPane>

        <TabPane tab="LLVM IR" key="ir">
          <Card className="editor-card">
            <div className="editor-wrapper">
              <Editor
                height="60vh"
                language="plaintext"
                value={irCode || '; 请先编译代码生成 LLVM IR'}
                theme="vs-dark"
                options={{
                  minimap: { enabled: false },
                  fontSize: 14,
                  readOnly: true,
                  automaticLayout: true,
                }}
              />
            </div>
          </Card>
        </TabPane>

        <TabPane tab="机器码" key="binary">
          <Card className="editor-card">
            <div className="editor-wrapper">
              <Editor
                height="60vh"
                language="plaintext"
                value={machineCode || '; 请先编译代码生成机器码'}
                theme="vs-dark"
                options={{
                  minimap: { enabled: false },
                  fontSize: 13,
                  readOnly: true,
                  automaticLayout: true,
                }}
              />
            </div>
          </Card>
        </TabPane>

        <TabPane tab="编译 Pass" key="passes">
          <Card className="editor-card">
            <div className="pass-list-container">
              <div className="toolbar">
                <Space>
                  <span>优化级别：</span>
                  <Select
                    value={optLevel}
                    onChange={handleOptLevelChange}
                    style={{ width: 120 }}
                  >
                    <Option value="O0">O0</Option>
                    <Option value="O1">O1</Option>
                    <Option value="O2">O2</Option>
                    <Option value="O3">O3</Option>
                  </Select>
                  <Button onClick={() => fetchCompilationPasses(optLevel)}>刷新</Button>
                </Space>
              </div>
              
              <h3>编译阶段</h3>
              <List
                size="small"
                dataSource={phases}
                renderItem={(item) => (
                  <List.Item>
                    <code>{item}</code>
                  </List.Item>
                )}
              />
              
              <h3 style={{ marginTop: '20px' }}>
                LLVM Passes 
                <span style={{ fontSize: '12px', color: '#999', marginLeft: '8px' }}>
                  (共 {compilationPasses.length} 个)
                </span>
              </h3>
              {loadingPasses ? (
                <Spin />
              ) : (
                <List
                  size="small"
                  dataSource={compilationPasses}
                  renderItem={(item: any) => (
                    <List.Item>
                      <code>{item.name}</code>
                    </List.Item>
                  )}
                />
              )}
            </div>
          </Card>
        </TabPane>

        <TabPane tab="Pass 对比" key="pass-compare">
          <Card className="editor-card">
            <Alert
              message="💡 推荐使用纯 IR 示例查看 Pass 效果"
              description="clang -O0 生成的 IR 包含大量 alloca 指令，某些 Pass（如 SimplifyCFG）效果不明显。建议直接使用纯 IR 示例。"
              type="info"
              showIcon
              style={{ marginBottom: 16 }}
            />
            
            <div className="pass-compare-toolbar" style={{ 
              marginBottom: 16, 
              padding: '12px', 
              background: '#fafafa', 
              borderRadius: 4,
              display: 'flex',
              alignItems: 'center',
              gap: '16px',
              flexWrap: 'wrap'
            }}>
              <div>
                <span style={{ marginRight: 8 }}>选择 Pass：</span>
                <Select
                  value={selectedPass}
                  onChange={setSelectedPass}
                  style={{ width: 350 }}
                  showSearch
                  placeholder="输入 Pass 名称搜索"
                  optionFilterProp="children"
                  filterOption={(input, option) => {
                    const children = option?.children as React.ReactNode;
                    const text = typeof children === 'string' ? children : '';
                    return text.toLowerCase().includes(input.toLowerCase());
                  }}
                >
                  {compilationPasses.map((pass, index) => (
                    <Option key={pass.name} value={pass.name}>
                      {index + 1}. {pass.name}
                    </Option>
                  ))}
                </Select>
              </div>
              
              <Space>
                <span style={{ color: '#666' }}>或加载 IR 示例：</span>
                <Select
                  onChange={(value) => {
                    const example = IR_EXAMPLES[value];
                    if (example) {
                      setIrCode(example.ir);
                      // 自动选择对应的 Pass
                      const passMap: Record<string, string> = {
                        'SimplifyCFG': 'SimplifyCFGPass',
                        'EarlyCSE': 'EarlyCSEPass',
                        'InstCombine': 'InstCombinePass',
                        'Mem2Reg': 'mem2reg',
                        'LoopUnroll': 'loop-unroll',
                        'LICM': 'licm',
                        'GVN': 'gvn'
                      };
                      const passName = passMap[value];
                      if (passName) {
                        setSelectedPass(passName);
                        // 延迟自动执行 Pass 对比
                        setTimeout(() => {
                          handleRunPass();
                        }, 300);
                      }
                      message.success(`已加载 ${example.name}，正在自动对比...`);
                    }
                  }}
                  style={{ width: 250 }}
                  placeholder="选择预设 IR 示例..."
                >
                  {Object.entries(IR_EXAMPLES).map(([key, example]) => (
                    <Option key={key} value={key}>
                      {example.name}
                    </Option>
                  ))}
                </Select>
              </Space>
              
              <Button
                type="primary"
                size="large"
                onClick={handleRunPass}
                loading={runningPass}
                disabled={!irCode || !selectedPass}
              >
                对比 Pass 效果
              </Button>
            </div>

            {(optLevel !== 'O0') && (
              <div style={{ 
                marginBottom: 8, 
                padding: '8px 16px', 
                background: '#fffbe6', 
                borderRadius: 4,
                fontSize: '13px',
                color: '#faad14',
                border: '1px solid #ffe58f'
              }}>
                <>
                  ⚠️ <strong>当前使用优化后的 IR ({optLevel})</strong> - IR 已经被多个 Pass 优化过
                  <br/>
                  ℹ️ 如需查看单个 Pass 的效果，请切换到"源代码编辑"页选择"O0 无优化"重新编译
                </>
              </div>
            )}
            {(optLevel === 'O0') && (
              <div style={{ 
                marginBottom: 8, 
                padding: '8px 16px', 
                background: '#e6f7ff', 
                borderRadius: 4,
                fontSize: '13px',
                color: '#1890ff',
                border: '1px solid #91d5ff'
              }}>
                <>
                  ✓ <strong>当前使用原始 IR (O0)</strong> - 可以查看每个 Pass 的独立优化效果
                </>
              </div>
            )}

            {passResult && (
              <div style={{ 
                marginBottom: 8, 
                padding: '8px 16px', 
                background: '#f6ffed', 
                borderRadius: 4,
                fontSize: '13px',
                color: '#52c41a',
                border: '1px solid #b7eb8f'
              }}>
                已执行：<strong>{selectedPass}</strong> | 
                {passResult.error ? (
                  <span style={{ color: '#faad14' }}>⚠️ {passResult.error}</span>
                ) : (
                  <>左：原始 IR ({passResult.before.length} 字符) | 右：优化后 ({passResult.after.length} 字符)</>
                )}
              </div>
            )}

            <div className="diff-editor-wrapper">
              {passResult ? (
                <DiffEditor
                  height="60vh"
                  language="plaintext"
                  original={passResult.before}
                  modified={passResult.after}
                  theme="vs-dark"
                  options={{
                    minimap: { enabled: false },
                    fontSize: 13,
                    automaticLayout: true,
                    renderSideBySide: true,
                    scrollBeyondLastLine: false,
                    wordWrap: 'on',
                  }}
                />
              ) : (
                <div className="empty-state">
                  <div>
                    <p style={{ fontSize: '16px', marginBottom: '8px' }}>
                      📌 Pass 对比使用流程：
                    </p>
                    <ol style={{ textAlign: 'left', lineHeight: '2', color: '#666' }}>
                      <li>在"源代码编辑"页编写或粘贴 C 代码</li>
                      <li><strong style={{ color: '#1890ff' }}>选择"无优化 (-O0)"编译</strong> - 获得原始 IR</li>
                      <li>点击"编译到 LLVM IR"生成中间代码</li>
                      <li>切换到"Pass 对比"页，从下拉列表选择一个 Pass</li>
                      <li>点击"对比 Pass 效果"按钮查看该 Pass 的优化作用</li>
                    </ol>
                    <div style={{ 
                      marginTop: '20px', 
                      padding: '12px', 
                      background: '#fffbe6',
                      borderRadius: 4,
                      borderLeft: '4px solid #faad14'
                    }}>
                      <p style={{ margin: '0 0 8px 0', fontWeight: 'bold', color: '#faad14' }}>
                        ⚠️ 关于优化级别的说明：
                      </p>
                      <ul style={{ margin: 0, paddingLeft: 20, lineHeight: '1.8', fontSize: '13px' }}>
                        <li><strong>-O0（推荐）</strong>：生成未优化的 IR，适合查看单个 Pass 的独立效果</li>
                        <li><strong>-O2</strong>：生成已优化的 IR，所有 Pass 都已执行，适合查看最终结果</li>
                      </ul>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </Card>
        </TabPane>

        <TabPane tab="示例代码" key="examples">
          <Card className="editor-card">
            <div className="pass-list-container">
              <h3>LLVM Pass 示例集合（纯 IR）</h3>
              <Alert
                message="💡 为什么要用纯 IR 示例？"
                description="clang -O0 从 C 代码生成的 IR 包含大量 alloca/store 指令，某些 Pass（如 SimplifyCFG）效果不明显。纯 IR 示例可以清晰展示 Pass 的优化效果。"
                type="info"
                showIcon
                style={{ marginBottom: 16 }}
              />
              <p style={{ color: '#666', marginBottom: '16px' }}>
                点击"加载此示例"将 IR 代码复制到编辑器，然后切换到"Pass 对比"页查看优化效果
              </p>
              
              <List
                size="small"
                dataSource={Object.entries(IR_EXAMPLES).map(([key, value]) => ({
                  passName: key,
                  ...value
                }))}
                renderItem={(item: any) => (
                  <List.Item
                    actions={[
                      <Button 
                        type="primary"
                        onClick={() => {
                          setIrCode(item.ir);
                          const passMap: Record<string, string> = {
                            'SimplifyCFG': 'SimplifyCFGPass',
                            'EarlyCSE': 'EarlyCSEPass',
                            'InstCombine': 'InstCombinePass',
                            'Mem2Reg': 'mem2reg',
                            'LoopUnroll': 'loop-unroll',
                            'LICM': 'licm',
                            'GVN': 'gvn'
                          };
                          if (passMap[item.passName]) {
                            setSelectedPass(passMap[item.passName]);
                          }
                          message.success(`已加载 ${item.name}，请切换到"Pass 对比"页`);
                        }}
                        size="small"
                      >
                        加载此示例
                      </Button>
                    ]}
                  >
                    <List.Item.Meta
                      title={item.name}
                      description={item.description}
                    />
                  </List.Item>
                )}
              />
              
              <div style={{ 
                marginTop: 24, 
                padding: '16px',
                background: '#f6ffed',
                border: '1px solid #b7eb8f',
                borderRadius: 4
              }}>
                <h4>📁 示例文件位置</h4>
                <p style={{ color: '#666', margin: '8px 0' }}>
                  所有示例文件已生成到：<code>/workspace/offline-compiler/example/</code>
                </p>
                <ul style={{ color: '#666', lineHeight: '1.8', margin: '8px 0' }}>
                  <li><code>{'{PassName}.c'}</code> - C 语言示例源代码</li>
                  <li><code>{'{PassName}_before.ll'}</code> - 优化前的 IR</li>
                  <li><code>{'{PassName}_after.ll'}</code> - 优化后的 IR</li>
                  <li><code>{'{PassName}_分析.md'}</code> - 详细分析文档</li>
                </ul>
              </div>
            </div>
          </Card>
        </TabPane>
      </Tabs>
    </div>
  );
}

export default App;
