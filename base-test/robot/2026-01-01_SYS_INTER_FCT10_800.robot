*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_FCT10_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_3}    SSS_FCT10_REQ_001
${exigences_cas_4}    SSS_FCT1_REQ_078

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @requirements: SSS_FCT1_REQ_007
    Contrôler les journaux
    Contrôler les journaux
    Provoquer le cas dégradé    ${DELAI}

Rejouer la séquence opérateur 2
    Documentation    @requirements: SSS_FCT1_REQ_089
    Provoquer le cas dégradé

Couper puis rétablir la liaison 3
    Documentation    @requirements: ${exigences_cas_3}
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 4
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_4} SSS_FCT1_REQ_007
    ...    @comment: repris de la campagne V1
    Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
