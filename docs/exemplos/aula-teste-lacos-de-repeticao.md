# Aula 3 — Laços de repetição em Python

Disciplina: Lógica de Programação · Material de teste do aivo

## 1. Para que serve um laço

Um laço de repetição executa o mesmo bloco de código várias vezes. Em vez de escrever
dez vezes `print("Olá")`, escrevemos a instrução uma vez e pedimos ao programa que a
repita. Python tem dois laços: o `for` e o `while`.

Regra prática desta disciplina:

- Use `for` quando você **sabe quantas vezes** vai repetir ou quer percorrer uma coleção.
- Use `while` quando a repetição **depende de uma condição** que muda durante a execução.

## 2. O laço `for`

O `for` percorre os elementos de uma sequência (lista, texto, intervalo) um por vez.

```python
frutas = ["maçã", "banana", "uva"]
for fruta in frutas:
    print(fruta)
```

Saída:

```
maçã
banana
uva
```

### 2.1 A função `range`

`range(n)` gera os números de 0 até n - 1. Ela aceita até três argumentos:
`range(início, fim, passo)`. O valor de `fim` **nunca** entra na sequência.

```python
for i in range(5):        # 0, 1, 2, 3, 4
    print(i)

for i in range(2, 10, 2): # 2, 4, 6, 8
    print(i)

for i in range(5, 0, -1): # 5, 4, 3, 2, 1 (contagem regressiva)
    print(i)
```

Erro comum: achar que `range(1, 10)` vai até 10. Ele vai até 9.

## 3. O laço `while`

O `while` repete enquanto a condição for verdadeira. A condição é testada **antes** de
cada repetição: se ela começar falsa, o bloco não executa nenhuma vez.

```python
saldo = 100
while saldo > 0:
    print("Saldo atual:", saldo)
    saldo = saldo - 30
print("Saldo esgotado")
```

### 3.1 Laço infinito

Se nada dentro do `while` muda a condição, o programa nunca sai do laço. No exemplo
acima, a linha `saldo = saldo - 30` é o que garante que o laço termina. Sem ela, o
programa imprimiria "Saldo atual: 100" para sempre. Para interromper um programa preso
em laço infinito no terminal, use `Ctrl + C`.

## 4. `break` e `continue`

- `break` encerra o laço imediatamente, mesmo que ainda faltem repetições.
- `continue` pula o restante do bloco e vai direto para a próxima repetição.

```python
for numero in range(1, 11):
    if numero % 2 == 0:
        continue          # pula os pares
    if numero > 7:
        break             # para ao passar de 7
    print(numero)         # imprime 1, 3, 5, 7
```

## 5. Acumuladores e contadores

Um padrão muito usado é acumular um valor a cada repetição. A variável acumuladora
precisa ser criada **antes** do laço, com o valor neutro da operação (0 para soma,
1 para multiplicação).

```python
notas = [7.5, 8.0, 6.0, 9.5]
soma = 0
for nota in notas:
    soma = soma + nota
media = soma / len(notas)
print("Média:", media)   # Média: 7.75
```

Para contar quantos elementos atendem a uma condição, usamos um contador:

```python
aprovados = 0
for nota in notas:
    if nota >= 7:
        aprovados += 1
print("Aprovados:", aprovados)   # Aprovados: 3
```

## 6. Laços aninhados

Um laço dentro de outro executa o laço interno por completo a cada volta do externo.
A tabuada é o exemplo clássico:

```python
for i in range(1, 4):
    for j in range(1, 4):
        print(i, "x", j, "=", i * j)
```

Com 3 voltas no laço externo e 3 no interno, o `print` executa 3 × 3 = 9 vezes.

## 7. Exercícios propostos

1. Escreva um programa que imprima os números de 1 a 100 que são múltiplos de 3.
2. Peça números ao usuário com `while` até ele digitar 0 e mostre a soma dos digitados.
3. Calcule o fatorial de um número `n` usando `for` (lembre que o acumulador começa em 1).
4. Mostre a tabuada do 1 ao 10 usando laços aninhados.

Dica do professor: antes de programar, escreva no papel quantas vezes o laço deve
repetir e qual condição faz ele parar. A maioria dos erros em laços é de limite
(um a mais ou um a menos) ou de condição que nunca fica falsa.
