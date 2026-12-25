*** Settings ***
Documentation    Fiche Robot du test SYS_SUP_TOME10_963.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_2}    SSS_TOME10_REQ_045

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    ...    @requirements: SSS_TOME10_REQ_006 SSS_TOME10_REQ_045
    Provoquer le cas dégradé
    Couper puis rétablir la liaison
    Contrôler les journaux

Provoquer le cas dégradé 2
    Documentation    @requirements: ${exigences_cas_2}
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux
    Provoquer le cas dégradé

Rejouer la séquence opérateur 3
    Documentation    @requirements: SSS_TOME10_REQ_082
    Contrôler les journaux
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
