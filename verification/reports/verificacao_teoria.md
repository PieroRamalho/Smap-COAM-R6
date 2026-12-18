# Verificação matemática independente da proposta ARMA–EDM

18/12/2026. Leitura de um agente que não escreveu as demonstrações. Este agente preparou a pesquisa de antecedentes e o comparador mensal externo. Portanto esta nota não constitui verificação independente desses dois produtos. Não foram consultados pareceres editoriais. Conferência algébrica e de condições de validade, sem mudança nos originais.

| Texto lido | SHA-256 |
|---|---|
| [artigo/theory.tex](../../paper/artigo/theory.tex) | `F87F1E159C2964B0206D07BB9300BF8BAE98BF3B63E54AA41CD8BE4A8B3C7ED4` |
| [suplemento/proofs.tex](../../paper/suplemento/proofs.tex) | `1E1B51A14B44F4DDC544E58A2235E4CB2D0B84AC418F1E652217E704841836E6` |

Os números de linha abaixo são os dessa leitura. Em caso de edição, usar os títulos e rótulos como referência.

**Segunda leitura, após correção em 18/12/2026.** Comparei os textos revistos com os dois originais acima. O manuscrito passou a explicitar offset zero na identidade gaussiana, métrica e penalidade fixas na sensibilidade e ausência de corte no exemplo. A proposição de risco no suplemento agora restringe a maximização ao caso irrestrito ou ao caso em que esse ótimo é admissível quase certamente para cada penalidade. Isso resolve a objeção matemática documentada a seguir. Não encontrei outra alteração substantiva entre essas duas leituras.

| Arquivo revisto | SHA-256 |
|---|---|
| `artigo/theory.tex` | `6C11004CC3F1506488883468FB89B2D12A8154340629C804B79F56F878038A92` |
| `suplemento/proofs.tex` | `1999CC0CF5014F2F815071B679452E67BBC7356488241A597A87C8DAE6904674` |

## Diagnóstico

O argumento de cruzamento e o limite de Kish são válidos sob suas hipóteses. Não encontrei lacuna que exija excluí-los. A afirmação sobre risco de parâmetros sob centro fixo precisa incluir a admissibilidade da solução quadrática irrestrita. As observações adicionais abaixo delimitam relações entre modelos e algoritmos. A validade da álgebra não atesta convergência de todos os ajustes.

### Uma hipótese necessária na proposição de risco

Em `proofs.tex`, linha 509, “Fixed-centre optimum for parameter risk”, a distribuição do ótimo local e as duas matrizes não bastam para calcular o risco do ótimo penalizado com restrições ativas. A proposição anterior pressupõe estacionariedade interior. Trazer essa condição explicitamente para o enunciado de risco. Redação possível em inglês.

> Assume that the local and penalised estimates are the unconstrained quadratic optima, or that these optima are feasible almost surely for every penalty considered.

Contraexemplo. Tome $G=I$, $m=1$, $J=\operatorname{diag}(1,4)$, $v_g=(0,0)$, $v_*=(2,0)$, $\hat v_\ell=(2+\epsilon_1,\epsilon_2/2)$, com sinais independentes e equiprováveis. Defina $L$ como a quadrática côncava centrada em $\hat v_\ell$, com Hessiana $-J$. A região permitida é $v_1+v_2\ge0$. O centro é admissível, a estimativa local é interior, sem viés e com a covariância pedida. Para $\lambda=4$ e os dois sinais negativos, a solução espectral é $(1/5,-1/4)$, fora da região. O ótimo restrito é $(3/13,-3/13)$. As outras três realizações são viáveis sem projeção. Assim a diferença de risco não se anula em esperança. Nem a convexidade da região, por si só, resolve o problema.

Com a hipótese acrescentada, a decomposição em direções está correta. O erro quadrático no eixo $j$ é $(a_j+\lambda^2D_j)/(a_j+\lambda)^2$. A derivada é $2a_j(\lambda D_j-1)/(a_j+\lambda)^3$. Se $D>0$ a soma decresce inicialmente e cresce para $\lambda$ suficientemente grande. Existe mínimo finito melhor que as duas extremidades. Isso não garante unicidade geral, otimalidade para o CRPS ou validade para um centro ajustado nos mesmos dados.

## Verificação do argumento de fronteira

Correspondência entre `theory.tex`, linha 479, e `proofs.tex`, linhas 283–404. Tome $a=a(0)>1$, $\alpha=1/a$, $p_0=p(0)$, $d_s=p_0-p(s)\sim cs$, $c>0$.

1. **Derivação da parte regular.** O sinal de $D$ confere. A derivada de $\int(F_s-F_*)^2$ é $2\int(F_0-F_*)\dot F_0$. A mudança de variável $v=F_0(z)$ no pedaço estritamente positivo troca $\dot Q_0$ por $-\dot F_0/f_0$. O sinal negativo cancela a troca de ordem de $F_*$ e $F_0$. O átomo não produz termo adicional na integral em $z$.
2. **Regularidade da inversa adaptada.** A derivada da beta em função das formas introduz somente constantes e logaritmos. A razão $(\dot F_s-p'(s))/f_s$ é $O(z(1+|\log z|))$ uniformemente perto de zero, inclusive quando $a(s)$ varia. Isso dá $H_s(w)-H_0(w)=o(s)$ para todo $w\to0$. Na extremidade superior a razão $\dot F_s/f_s$ é $O((1-z)(1+|\log(1-z)|))$. Uniformidade requer formas afastadas de zero na vizinhança compacta, o que segue da continuidade.
3. **Nó mais próximo.** Com $H'_0(w)\sim K\alpha w^{\alpha-1}$, integrar a derivada no intervalo entre $(\delta_J)_+$ e $(\delta_J+d_s)_+$ preserva o erro relativo mesmo quando o incremento é muito menor que a distância inicial. Subtrair duas expansões apenas pontuais de $H_0$ não daria esse controle. A integral de perda usa $F_*(z)-v$ mesmo quando a verdade tem átomos. A continuidade à direita basta na fronteira.
4. **Demais nós.** Abaixo de $p_0$ só se movem níveis dentro de $d_s$. Nessa faixa, $O(s^{\alpha-1})$ fica dominado por uma constante vezes $|v-p_0|^{\alpha-1}$. Acima de $p_0$ a estimativa resulta da concavidade da potência. Uma vez removido um nó mais próximo, mesmo em empate, o $k$-ésimo dos restantes dista ao menos $k/[2(J+1)]$. O limite da soma próxima é controlado por $O(r^\alpha)$, uniformemente em $J,s$. O acoplamento com um uniforme trata a região distante. Como a inversa é estritamente crescente no ramo positivo, saltos da verdade atingem apenas um conjunto nulo nessa região.
5. **Critério de recuperação.** A cota para $\Psi$ em cada lado de zero dá a suficiência. Para a necessidade, $s_J=2|\delta_J|/c$ na subsequência de denominadores limitados coloca $\delta_J/d_{s_J}$ perto de $\pm1/2$. Ali $\Psi$ permanece positiva e $T_J/s_J$ fica afastado de zero. É legítimo extrair distâncias estritamente decrescentes e interpolar os outros índices. A comparação exige o quantificador “para toda sequência de incrementos” e $C_0\ne0$.
6. **Conferência independente do coeficiente.** Para $b=1$ com formas fixas, a inversa no ramo positivo é $[(v-p(s))/(1-p(s))]^{1/a}$. Na coincidência exata $v=p_0$, ela vale $(cs/(1-p_0+cs))^\alpha$ para $p(s)=p_0-cs$. A escolha de verdade $F_*(z)=q+(1-q)z$ dá perda média adicional do nó igual a $[2(q-p_0)Q_s+(1-q)Q_s^2]/J$. Daí sai o coeficiente do texto porque $a\,\mathrm B(a,1)=1$. Quando $q=p_0$ resta um termo de ordem $s^{2\alpha}/J$. Pode superar a ordem $s$ em grade fixa para $a>2$. É essencial manter a ressalva de que o termo líder nulo não resolve o limite das inclinações.

## Verificação do limite de Kish

Correspondência entre `ed:kish` e `edp:asymptotics`, linhas 135–202 do suplemento.

- Para um núcleo compacto limitado na escala $b_n$, a massa é $O(b_n^E)$ pela densidade marginal local. Os atrasos sobrepostos em quantidade fixa produzem no máximo a mesma ordem por par, sem exigir densidade conjunta nesse trecho. Entre $k_0$ e $q_n$, a densidade conjunta uniformemente limitada produz $O(b_n^{2E})$, inclusive com marcas. Após $q_n$ a soma de covariâncias é $O(n^{-3})$ por índice. Ao normalizar surgem $1/(nb_n^E)$, $q_n/n$ e $n^{-4}b_n^{-2E}$. O terceiro é $n^{-2}/(nb_n^E)^2\to0$. Não falta uma condição extra de ordem logarítmica.
- O verdadeiro fator temporal máximo $a_*$ precisa ser alcançável em torno da consulta. A condição de densidade positiva para alguma marca maximizadora garante isso. Aplicar a lei local à bola de raio $\varepsilon b_n$ e usar a convergência ergódica de $\bar d$ permite substituir o máximo empírico e a largura aleatória por limites sem assumir independência.
- A comparação superior e inferior está na direção certa. Maior largura e menor limiar aumentam a potência retida. Os cortes têm fronteira de medida nula, inclusive quando o raio colapsa a zero. Para $c_0=0$ o controle da cauda exponencial por esperança e Markov permite remover o raio fixo após a passagem ao limite. Interpretar o limite superior da integral como $\infty$ por convenção evita avaliar divisão por zero.
- Como verificação de escala, em uma dimensão com marca única $a_*=1$ e sem corte, integrações diretas do núcleo bilateral dão $M_1=2f(x)$, $M_2=f(x)$, logo $m/(nb_n)\to4f(x)$. Isto confirma o fator angular e o expoente da largura.
- Limitação substantiva. O teorema usa dimensão fixa, consulta fixa, fator temporal com conjunto finito de marcas e densidade contínua perto de $x$. A série com muitos zeros e o calendário cronológico com desconto crescente de idade não estão automaticamente nesse regime. Não usar o limite como explicação quantitativa da escolha de $E$ ou garantia de consistência no microbioma.
- A perturbação da âncora segue de $D_b^{-1}(\bar A+\lambda G)D_b^{-1}$ ter inversa de ordem $1/m$ e do segundo membro transformado ser de ordem $\lambda/b$. A ordem adicional para a inclinação e o exemplo $b=m^{-1/2}$ conferem por inversão direta da matriz. A curvatura continua sendo hipótese, inclusive para uma coluna residual gerada.

## Outras verificações

| Local | Checagem e limitação |
|---|---|
| `ed:background` e `ed:zib` | O conjunto de atrasos relativos ao alvo é $h+j\tau$. A correspondência densa com ordem $p=E$ exige $h=\tau=1$. As CDFs dadas tomam valor $1/2$ na mediana. A média ZIB é $(1-\pi)\mu$. O gradiente da superfície inclui a variação do coeficiente com o ponto de consulta. |
| `ed:freeze` e `ed:generated` | A recursão das diferenças tem sinal negativo no termo $dI_te_t$. A série geométrica a partir de profundidade um dá $\kappa/(1-\kappa)$. Fixar offsets, trajetórias, pesos e reinícios. Se o offset também for parâmetro do ensaio, a cota precisa incluir sua derivada. O termo $-\lambda(\mathrm dG)(\hat v-v_g)$ no diferencial implícito está correto. Não estender a inferência através da seleção. |
| `ed:gaussian` | O quadrado dos multiplicadores reproduz os pesos normalizados a menos de um fator comum. A variância ponderada divide por $m$. Explicitar que o offset é zero ou foi previamente descontado também no caso de ligação identidade. A identidade se aplica ao conjunto de soluções. Para coeficientes únicos é necessário posto completo ou uma escolha comum de inversa generalizada. |
| `ed:projection` | A decomposição é pitagórica pelo condicionamento iterado. A cota inferior decorre da diferença entre as médias e do mínimo de $\sigma'$ no intervalo compacto. A superior usa um envelope integrável da derivada da densidade para controlar a derivada da CDF. A probabilidade de zero e a precisão devem ser mensuráveis na informação menor. Com a escolha de estado fixada, o ganho informacional pode anular-se por redundância do resíduo. |
| `ed:sensitivity` | Os sinais das derivadas dos pesos, de $m$ e da solução estacionária conferem. Devem ficar fixos $\lambda,G,v_g$ e a composição do conjunto retido. O exemplo de dois pontos requer ausência de corte ou $c_0<1/2$. Se $c_0\ge1/2$ o primeiro ponto fica inicialmente excluído. Suporte, truncamento numérico e limites ativos podem invalidar a derivada. |
| `ed:compute` e `edp:crps` | Os dois escores da log-verossimilhança beta conferem. A integração por partes usa $z(1-z)f(z)\to0$ nas extremidades para formas positivas. As combinações zero–positivo produzem $\pi(1-\pi)\mu$ na meia distância. A derivada de $J_0$ cancela $2\varphi^2$ com $\sqrt{2/\pi}\varphi(\sqrt2u)$. A correção por pares distintos exige sorteios independentes. |
| `edp:anchor`, restrições e invariância | A comparação em $v_g$ e a coercividade bastam para o limite global quando $G\succ0$. A uniformidade dos pesos recupera o global somente se a função objetivo for a mesma. Isso pode falhar com resíduos congelados. A transformação afim exige transportar o domínio para sua imagem inversa, a métrica por congruência e a coluna gerada sem alterar os pesos. |
| `edp:anchor`, média ponderada e centro aleatório | Integrar a Hessiana entre as soluções conduz exatamente à matriz $J$ do texto. A fórmula de redução em direções exige $J,G\succ0$. O risco compartilhado tem denominador $\mathbb E[(U-V)^2]$, o ótimo projetado e o exemplo $\lambda_*=(1-a/N)/D$ conferem. |
| Separação do ZIB | O argumento exige produto de domínios, parâmetros distintos e métrica sem bloco cruzado. A soma de log-verossimilhança logística e penalidade estritamente côncava tem máximo finito para $\lambda>0$ com métrica definida positiva. A interpretação do fator $N_+/N$ mantém a mesma unidade do bloco positivo. |
| `edp:continuation` | Para penalidade grande a cota de comparação fornece vizinhança interior e a equação estacionária melhora a ordem para $1/\lambda$. A derivada do ramo é $-H_\lambda^{-1}x_\lambda$. No teste de Newton, o erro inicial é menor que $r/2$ e o fator de contração máximo é $L_Hr/(4m_0)<1$. Isso não certifica iterações truncadas de Fisher. |

**Conclusão de escopo.** A revisão é das demonstrações nos dois arquivos identificados. A admissibilidade da solução irrestrita e os limites de interpretação precisam acompanhar qualquer transcrição para os PDFs. A nota não comprova originalidade histórica, desempenho empírico, significância do eixo MA, consistência de um estimador local com dimensão crescente ou aprovação dos autores.

