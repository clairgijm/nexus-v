*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_TOME3_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME4_REQ_025
${base_cas_2}    SSS_TOME4_REQ_055
${exigences_cas_2}    ${base_cas_2}
${exigences_cas_3}    SSS_TOME4_REQ_088
${exigences_cas_5}    SSS_TOME4_REQ_061

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_1}
    Couper puis rétablir la liaison    ${DELAI}
    Lancer le scénario nominal

Contrôler les journaux 2
    Documentation    @requirements: ${exigences_cas_2}
    Lancer le scénario nominal    ${DELAI}
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 3
    Documentation    @requirements: ${exigences_cas_3}
    Provoquer le cas dégradé    ${DELAI}
    Contrôler les journaux

Vérifier l'affichage de l'IHM 4
    Documentation    @author: L. Petit
    ...    @requirements: SSS_TOME3_REQ_099 SSS_TOME4_REQ_088 SSS_TOME4_REQ_061
    ...    @writingStatus: brouillon
    ...    @comment: dépend du simulateur
    Contrôler les journaux

Couper puis rétablir la liaison 5
    Documentation    @requirements: ${exigences_cas_5}
    ...    @author: C. Bernard
    ...    @writingStatus: relu
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
