# Each tuple defines the node's parent (earlier index), label, and explanation.
TOPICS = [
("唐代三省六部制","hierarchy","中央行政中的决策、审议与执行","organization",[
(-1,"皇帝","裁定重大政务，发布诏令。"),(0,"中书省","参与决策，起草诏令。"),(0,"门下省","审议诏令，可以封驳。"),(0,"尚书省","统辖六部，负责政令执行。"),
*[(3,n,d) for n,d in zip("吏部 户部 礼部 兵部 刑部 工部".split(),["官员选授与考核","户籍、土地与赋税","礼仪与科举","武官选授与军政","刑律与司法行政","工程与营造"])] ]),
("皇权与相权的演变","timeline","从秦汉至明清的制度变迁","era",[(-1,"秦汉","丞相辅佐皇帝处理政务。"),(0,"隋唐","三省分担决策、审议和执行。"),(1,"宋代","中书门下与枢密院分掌政务和军务。"),(2,"明代","废除丞相，内阁参与机务。"),(3,"清代","军机处协助皇帝办理军政要务。")]),
("美联储的组织架构","relation","美国中央银行系统中的机构与政策职责","organization",[(-1,"联邦储备系统","美国的中央银行体系。"),(0,"理事会","监督储备银行并参与货币政策制定。"),(0,"储备银行","十二家地区储备银行承担地区性职责。"),(0,"公开市场委员会","负责决定公开市场操作的政策方向。")]),
("Transformer 的运行原理","relation","以编码器为例理解信息如何流动","concept",[(-1,"输入词元","将文本切分成模型词表中的单位。"),(0,"嵌入与位置编码","将词元和位置信息转换为向量表示。"),(1,"自注意力","按上下文相关性加权聚合各位置的信息。"),(2,"前馈网络","逐位置对表示做非线性变换。"),(3,"上下文表示","每个位置都编码了上下文信息。")]),
("公司的股权结构","hierarchy","用一个虚构的持股案例理解股权分配","role",[(-1,"示例公司","本案例假设公司只有一类普通股。"),(0,"创始团队","假设合计持有 60% 股份。"),(0,"投资机构","假设持有 30% 股份。"),(0,"员工持股平台","假设持有 10% 股份。")]),
("哲学中的知识论","relation","认识知识、信念与证成","concept",[(-1,"知识论","研究知识的性质、来源与界限。"),(0,"信念","主体对命题所持的态度。"),(0,"证成","支持信念的理由或根据。"),(0,"真理","讨论命题为真的条件。")])]
KEYS=[("三省","六部","唐代","tang"),("皇权","相权","imperial"),("美联储","联邦储备","federal reserve"),("transformer","注意力"),("公司","股权","ownership"),("哲学","知识论","philosophy","what is knowledge")]

def mock_graph(question):
    idx=next((i for i,keys in enumerate(KEYS) if any(k in question.lower() for k in keys)),None)
    if idx is None:
        return dict(schemaVersion="1.0",title=question,description="Mock 自定义主题 · 仅演示问题拆解",diagramType="relation",nodes=[dict(id="n0",label=question,type="concept",description="在模型模式下可生成此问题的知识内容。")],edges=[],sources=[],suggestedQuestions=[])
    title,kind,desc,typ,rows=TOPICS[idx]
    rel,label=[("authority","统辖"),("temporal","之后"),("containment","包含"),("workflow","传递至"),("ownership","持股"),("association","相关")][idx]
    nodes=[]; edges=[]
    for i,(parent,name,detail) in enumerate(rows):
        nodes.append(dict(id=f"n{i}",label=name,type="role" if idx==0 and i==0 else typ,description=detail,timeRange=name if idx==1 else None))
        if parent>=0:
            a,b=(i,parent) if idx==4 else (parent,i)
            edges.append(dict(id=f"e{i}",source=f"n{a}",target=f"n{b}",type=rel,label=label))
    return dict(schemaVersion="1.0",title=title,description=desc,diagramType=kind,nodes=nodes,edges=edges,suggestedQuestions=[f"{nodes[1]['label']}有什么作用？"])
