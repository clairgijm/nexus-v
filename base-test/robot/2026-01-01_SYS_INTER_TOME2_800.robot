*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_TOME2_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME3_REQ_113
${exigences_cas_3}    SSS_TOME3_REQ_106
${exigences_cas_4}    SSS_TOME3_REQ_047

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @requirements: ${exigences_cas_1} SSS_TOME2_REQ_054
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 2
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_TOME2_REQ_054
    ...    @writingStatus: validé
    Contrôler les journaux
    Contrôler les journaux

Couper puis rétablir la liaison 3
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: ${exigences_cas_3}
    Contrôler les journaux

Vérifier l'affichage de l'IHM 4
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_4}
    ...    @writingStatus: brouillon
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
