#include <stdio.h>

// Ato anatin'ity fonction ity no hanao calcul somme
int somme(int x, int y)
//(int somme) = int : int no karanzan'ny résultat azo ato rehefa vita ny calcul tokony hatao ato
//(int somme) = somme :anarana fonction nosafidiana fotsiny, tsy manova na inona na inona
// (int x, int y) : mila variable roa isika hahafahana manao ny calcul ato. x ny voalohany ary y ny faharoa
{
    return x + y;
//Atao ny calcul x+y, ary averina any amin'izay nangataka ny résultat
}

int main()
{
    int A, B, S;

    printf("Entrez la valeur de A : ");
    scanf("%d", &A);

    printf("Entrez la valeur de B : ");
    scanf("%d", &B);


//appel fonction somme
    S = somme(A, B);
// somme(A, B) : antsoy ny fonction somme, omena valeur A sy B izy satria ilainy izany hahafahany manao calcul,
// S = somme(A, B) : tehirizo ao amin'ny variable S ny valiny

    printf("La somme S = %d\n", S);

    return 0;
}






